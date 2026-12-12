package com.portingdeadmods.indrec.content.blockentities;

import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.handlers.energy.EnergyHandlerImpl;
import com.portingdeadmods.indrec.handlers.items.LimitedItemHandler;
import com.portingdeadmods.indrec.registries.IRMachines;
import com.portingdeadmods.indrec.registries.IRSoundEvents;
import com.portingdeadmods.portingdeadlibs.utils.SerializerUtils;
import com.portingdeadmods.portingdeadlibs.utils.capabilities.HandlerUtils;
import it.unimi.dsi.fastutil.ints.IntSet;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import it.unimi.dsi.fastutil.longs.LongSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.SectionPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BucketPickup;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FlowingFluid;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.neoforged.neoforge.capabilities.BlockCapabilityCache;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.IFluidHandlerItem;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;

/**
 * Pumps the fluid below it, one bucket per operation, into its tank and pushes it into neighboring fluid handlers.
 * A fluid body with at least {@link IRConfig#pumpEndlessThreshold} connected source blocks counts as endless and is
 * never drained (like Nether lava seas). Other bodies are drained farthest block first, but only inside the pump's
 * {@link Area}, so the rest of the pool stays connected to the intake until the end.
 */
public class PumpBlockEntity extends MachineBlockEntity {
    public static final int INPUT_SLOT = 0;
    public static final int OUTPUT_SLOT = 1;
    public static final int BATTERY_SLOT = 2;
    private static final int BUCKET = FluidType.BUCKET_VOLUME;
    // How often an endless body gets counted again, and how often an idle pump looks for new fluid
    private static final int RESCAN_INTERVAL = 6_000;
    private static final int IDLE_RESCAN_INTERVAL = 100;
    private static final int OUTPUT_RATE = 1_000;

    private final IItemHandler exposedItemHandler;
    private final IFluidHandler exposedFluidHandler;
    private final List<BlockCapabilityCache<IFluidHandler, Direction>> outputCaches;
    // Sources to drain, farthest from the intake first
    private final ArrayDeque<BlockPos> drainQueue;
    private Area area;
    private SourceState sourceState;
    private int remainingSources;
    private @Nullable BlockPos intake;
    private @Nullable Fluid intakeFluid;
    private long nextScanTime;
    private int pumpTimer;

    public PumpBlockEntity(BlockPos blockPos, BlockState blockState) {
        super(IRMachines.PUMP, blockPos, blockState);
        this.addMachineEuStorage(EnergyHandlerImpl.NoDrain::new, this::onEuChanged);
        this.addItemHandler(HandlerUtils::newItemStackHandler, builder -> builder
                .slots(3)
                .onChange(this::onItemsChanged)
                .validator((slot, stack) -> switch (slot) {
                    case INPUT_SLOT -> stack.getCapability(Capabilities.FluidHandler.ITEM) != null;
                    case OUTPUT_SLOT -> false;
                    case BATTERY_SLOT -> this.isValidChargingItem(stack);
                    default -> throw new IllegalStateException("No slot " + slot + " on the Pump");
                }));
        this.addHandler(Capabilities.FluidHandler.BLOCK, HandlerUtils.newFluidTank(
                (tank, fluid) -> true,
                tank -> IRConfig.pumpFluidCapacity,
                this::onFluidsChanged,
                1
        ), SerializerUtils::fluidTank);

        this.exposedItemHandler = new LimitedItemHandler(this.getItemHandler(),
                IntSet.of(INPUT_SLOT),
                IntSet.of(OUTPUT_SLOT),
                IntSet.of(BATTERY_SLOT));
        this.exposedFluidHandler = new DrainOnlyFluidHandler(this.getFluidHandler());
        this.outputCaches = new ArrayList<>();
        this.drainQueue = new ArrayDeque<>();
        this.area = Area.CHUNK;
        this.sourceState = SourceState.NONE;
    }

    @Override
    public void tick() {
        if (this.level instanceof ServerLevel serverLevel) {
            this.tickContainerFilling();
            this.pushFluid(serverLevel);
        }

        super.tick();
    }

    @Override
    protected void tickRecipe() {
        if (!(this.level instanceof ServerLevel serverLevel)) return;
        if (++this.pumpTimer < Math.max(1, IRConfig.pumpInterval)) return;
        this.pumpTimer = 0;

        boolean pumped = this.tryPump(serverLevel);
        this.setActive(pumped);
        if (pumped) {
            this.level.playSound(null, this.worldPosition, IRSoundEvents.MACHINE.get(), SoundSource.BLOCKS, 0.35f, 1f);
        }
    }

    private boolean tryPump(ServerLevel level) {
        IFluidHandler tank = this.getFluidHandler();
        if (tank.getTankCapacity(0) - tank.getFluidInTank(0).getAmount() < BUCKET) return false;
        int energy = IRConfig.pumpEnergyUsage;
        if (this.getEuStorage().forceDrainEnergy(energy, true) != energy) return false;

        BlockPos intakePos = this.findIntake(level);
        if (intakePos == null) {
            this.forgetScan();
            this.setSourceState(SourceState.NONE, 0);
            return false;
        }

        Fluid source = getSourceFluid(level.getFluidState(intakePos).getType());
        if (!intakePos.equals(this.intake) || this.intakeFluid != source || level.getGameTime() >= this.nextScanTime) {
            this.scan(level, intakePos, source);
        }

        FluidStack pumped = new FluidStack(source, BUCKET);
        FluidStack stored = tank.getFluidInTank(0);
        if (!stored.isEmpty() && !FluidStack.isSameFluidSameComponents(stored, pumped)) return false;

        if (this.sourceState != SourceState.ENDLESS) {
            if (!this.drainNextSource(level, source)) {
                this.setSourceState(SourceState.DRAINED, 0);
                this.nextScanTime = level.getGameTime() + IDLE_RESCAN_INTERVAL;
                return false;
            }
            this.setSourceState(SourceState.FINITE, this.drainQueue.size());
        }

        tank.fill(pumped, IFluidHandler.FluidAction.EXECUTE);
        this.getEuStorage().forceDrainEnergy(energy, false);
        return true;
    }

    /**
     * The first fluid block below the pump, looking down through air like a hose
     */
    private @Nullable BlockPos findIntake(Level level) {
        BlockPos.MutableBlockPos pos = this.worldPosition.below().mutable();
        for (int i = 0; i < Math.max(1, IRConfig.pumpMaxDepth) && !level.isOutsideBuildHeight(pos); i++, pos.move(Direction.DOWN)) {
            BlockState state = level.getBlockState(pos);
            if (!state.getFluidState().isEmpty()) return pos.immutable();
            if (!state.isAir()) return null;
        }
        return null;
    }

    /**
     * Follows the fluid body from the intake through loaded chunks. It's endless once enough sources are found,
     * otherwise the sources inside the area are queued for draining, farthest first
     */
    private void scan(ServerLevel level, BlockPos intakePos, Fluid source) {
        this.intake = intakePos;
        this.intakeFluid = source;
        this.drainQueue.clear();
        this.nextScanTime = level.getGameTime() + RESCAN_INTERVAL;

        int threshold = IRConfig.pumpEndlessThreshold;
        int range = IRConfig.pumpSearchRange;
        // Keeps a scan through a huge body of mostly flowing fluid from running away
        int maxFluidBlocks = Math.max(threshold, 0) * 2 + 4_096;
        LongSet visited = new LongOpenHashSet();
        ArrayDeque<BlockPos> queue = new ArrayDeque<>();
        List<BlockPos> areaSources = new ArrayList<>();
        int sources = 0;
        int fluidBlocks = 0;

        queue.add(intakePos);
        visited.add(intakePos.asLong());
        while (!queue.isEmpty() && fluidBlocks < maxFluidBlocks) {
            BlockPos pos = queue.poll();
            fluidBlocks++;
            if (level.getFluidState(pos).isSource()) {
                sources++;
                if (threshold > 0 && sources >= threshold) {
                    this.setSourceState(SourceState.ENDLESS, 0);
                    return;
                }
                if (this.isInArea(pos)) {
                    areaSources.add(pos);
                }
            }

            for (Direction direction : Direction.values()) {
                BlockPos next = pos.relative(direction);
                if (Math.abs(next.getX() - this.worldPosition.getX()) > range || Math.abs(next.getZ() - this.worldPosition.getZ()) > range) continue;
                if (level.isOutsideBuildHeight(next) || !level.isLoaded(next) || !visited.add(next.asLong())) continue;

                FluidState fluidState = level.getFluidState(next);
                if (!fluidState.isEmpty() && fluidState.getType().isSame(source)) {
                    queue.add(next);
                }
            }
        }

        for (int i = areaSources.size() - 1; i >= 0; i--) {
            this.drainQueue.add(areaSources.get(i));
        }
        this.setSourceState(this.drainQueue.isEmpty() ? SourceState.DRAINED : SourceState.FINITE, this.drainQueue.size());
    }

    private boolean drainNextSource(ServerLevel level, Fluid source) {
        while (!this.drainQueue.isEmpty()) {
            BlockPos pos = this.drainQueue.poll();
            if (!level.isLoaded(pos)) continue;

            BlockState state = level.getBlockState(pos);
            FluidState fluidState = state.getFluidState();
            if (!fluidState.isSource() || !fluidState.getType().isSame(source)) continue;
            // Handles fluid blocks and waterlogged blocks alike
            if (state.getBlock() instanceof BucketPickup pickup && !pickup.pickupBlock(null, level, pos, state).isEmpty()) {
                return true;
            }
        }
        return false;
    }

    private boolean isInArea(BlockPos pos) {
        int radius = this.area.chunkRadius();
        return Math.abs(SectionPos.blockToSectionCoord(pos.getX()) - SectionPos.blockToSectionCoord(this.worldPosition.getX())) <= radius
                && Math.abs(SectionPos.blockToSectionCoord(pos.getZ()) - SectionPos.blockToSectionCoord(this.worldPosition.getZ())) <= radius;
    }

    private static Fluid getSourceFluid(Fluid fluid) {
        return fluid instanceof FlowingFluid flowingFluid ? flowingFluid.getSource() : fluid;
    }

    private void forgetScan() {
        this.intake = null;
        this.intakeFluid = null;
        this.drainQueue.clear();
    }

    private void pushFluid(ServerLevel level) {
        IFluidHandler tank = this.getFluidHandler();
        if (tank.getFluidInTank(0).isEmpty()) return;

        if (this.outputCaches.isEmpty()) {
            for (Direction direction : Direction.values()) {
                // The intake is below
                if (direction == Direction.DOWN) continue;
                this.outputCaches.add(BlockCapabilityCache.create(Capabilities.FluidHandler.BLOCK, level, this.worldPosition.relative(direction), direction.getOpposite()));
            }
        }

        for (BlockCapabilityCache<IFluidHandler, Direction> cache : this.outputCaches) {
            FluidStack stored = tank.getFluidInTank(0);
            if (stored.isEmpty()) return;

            IFluidHandler target = cache.getCapability();
            if (target == null) continue;

            int filled = target.fill(stored.copyWithAmount(Math.min(stored.getAmount(), OUTPUT_RATE)), IFluidHandler.FluidAction.EXECUTE);
            if (filled > 0) {
                tank.drain(filled, IFluidHandler.FluidAction.EXECUTE);
            }
        }
    }

    /**
     * Fills empty containers (buckets, fluid cells) from the tank, but only once the tank can fill them completely
     */
    private void tickContainerFilling() {
        IItemHandler itemHandler = this.getItemHandler();
        ItemStack inputStack = itemHandler.getStackInSlot(INPUT_SLOT);
        if (inputStack.isEmpty()) return;

        IFluidHandler tank = this.getFluidHandler();
        FluidStack stored = tank.getFluidInTank(0);
        if (stored.isEmpty()) return;

        // Fluid item handlers only work on single items
        ItemStack singleItem = inputStack.copyWithCount(1);
        IFluidHandlerItem itemFluidHandler = singleItem.getCapability(Capabilities.FluidHandler.ITEM);
        if (itemFluidHandler == null) return;

        int space = itemFluidHandler.fill(stored.copyWithAmount(Integer.MAX_VALUE), IFluidHandler.FluidAction.SIMULATE);
        if (space <= 0 || space > stored.getAmount()) return;

        int filled = itemFluidHandler.fill(stored.copyWithAmount(space), IFluidHandler.FluidAction.EXECUTE);
        ItemStack filledContainer = itemFluidHandler.getContainer();
        IItemHandlerModifiable modifiableHandler = (IItemHandlerModifiable) itemHandler;
        if (filled <= 0 || !forceInsertItem(modifiableHandler, OUTPUT_SLOT, filledContainer, true, this::onItemsChanged).isEmpty()) {
            // Output slot is full, wait until there is space for the filled container
            return;
        }

        itemHandler.extractItem(INPUT_SLOT, 1, false);
        forceInsertItem(modifiableHandler, OUTPUT_SLOT, filledContainer, false, this::onItemsChanged);
        tank.drain(filled, IFluidHandler.FluidAction.EXECUTE);
    }

    public void cycleArea() {
        this.area = this.area.next();
        // Drain the new area from the next operation on
        this.forgetScan();
        this.setChanged();
        this.updateData();
    }

    private void setSourceState(SourceState sourceState, int remainingSources) {
        if (this.sourceState != sourceState || this.remainingSources != remainingSources) {
            this.sourceState = sourceState;
            this.remainingSources = remainingSources;
            this.setChanged();
            this.updateData();
        }
    }

    public Area getArea() {
        return this.area;
    }

    public SourceState getSourceState() {
        return this.sourceState;
    }

    public int getRemainingSources() {
        return this.remainingSources;
    }

    @Override
    public IItemHandler getItemHandlerOnSide(Direction direction) {
        return this.exposedItemHandler;
    }

    @Override
    public IFluidHandler getFluidHandlerOnSide(Direction direction) {
        return this.exposedFluidHandler;
    }

    @Override
    protected void loadData(CompoundTag tag, HolderLookup.Provider provider) {
        super.loadData(tag, provider);

        this.area = Area.byName(tag.getString("area"));
        this.sourceState = SourceState.byName(tag.getString("source_state"));
        this.remainingSources = tag.getInt("remaining_sources");
    }

    @Override
    protected void saveData(CompoundTag tag, HolderLookup.Provider provider) {
        super.saveData(tag, provider);

        tag.putString("area", this.area.getName());
        tag.putString("source_state", this.sourceState.getName());
        tag.putInt("remaining_sources", this.remainingSources);
    }

    public enum Area {
        CHUNK("chunk", 0),
        CHUNKS_3X3("chunks_3x3", 1);

        private final String name;
        private final int chunkRadius;

        Area(String name, int chunkRadius) {
            this.name = name;
            this.chunkRadius = chunkRadius;
        }

        public String getName() {
            return this.name;
        }

        public int chunkRadius() {
            return this.chunkRadius;
        }

        public Area next() {
            return values()[(this.ordinal() + 1) % values().length];
        }

        public static Area byName(String name) {
            for (Area area : values()) {
                if (area.name.equals(name)) return area;
            }
            return CHUNK;
        }
    }

    public enum SourceState {
        NONE("none"),
        FINITE("finite"),
        ENDLESS("endless"),
        DRAINED("drained");

        private final String name;

        SourceState(String name) {
            this.name = name;
        }

        public String getName() {
            return this.name;
        }

        public static SourceState byName(String name) {
            for (SourceState state : values()) {
                if (state.name.equals(name)) return state;
            }
            return NONE;
        }
    }

    /**
     * What pipes and neighbors see: they can take fluid out, but not put any in
     */
    private record DrainOnlyFluidHandler(IFluidHandler inner) implements IFluidHandler {
        @Override
        public int getTanks() {
            return this.inner.getTanks();
        }

        @Override
        public @NotNull FluidStack getFluidInTank(int tank) {
            return this.inner.getFluidInTank(tank);
        }

        @Override
        public int getTankCapacity(int tank) {
            return this.inner.getTankCapacity(tank);
        }

        @Override
        public boolean isFluidValid(int tank, @NotNull FluidStack stack) {
            return false;
        }

        @Override
        public int fill(@NotNull FluidStack resource, @NotNull FluidAction action) {
            return 0;
        }

        @Override
        public @NotNull FluidStack drain(@NotNull FluidStack resource, @NotNull FluidAction action) {
            return this.inner.drain(resource, action);
        }

        @Override
        public @NotNull FluidStack drain(int maxDrain, @NotNull FluidAction action) {
            return this.inner.drain(maxDrain, action);
        }
    }
}
