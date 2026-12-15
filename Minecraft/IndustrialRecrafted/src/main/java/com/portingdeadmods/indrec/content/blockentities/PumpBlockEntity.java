package com.portingdeadmods.indrec.content.blockentities;

import com.portingdeadmods.indrec.content.menus.ChargingSlot;
import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.api.blockentities.UpgradeBlockEntity;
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
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BucketPickup;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FlowingFluid;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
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
 * Pumps a fluid from below it, one bucket per operation, into its tank and pushes it into neighboring fluid handlers.
 * Like a well, it reaches straight down through any blocks, up to {@link IRConfig#pumpMaxDepth}; the fluids found in
 * that column are listed in its menu, and the player picks which one it pumps (the nearest one at first).
 * A fluid body with at least {@link IRConfig#pumpEndlessThreshold} connected source blocks counts as endless and is
 * never drained (like Nether lava seas). Other bodies are drained farthest block first, but only inside the pump's
 * {@link Area}, so the rest of the pool stays connected to the intake until the end.
 * Takes overclocker, energy and transformer upgrades, which work like on the processing machines.
 */
public class PumpBlockEntity extends MachineBlockEntity implements UpgradeBlockEntity {
    public static final int INPUT_SLOT = 0;
    public static final int OUTPUT_SLOT = 1;
    public static final int BATTERY_SLOT = 2;
    public static final int MAX_LISTED_FLUIDS = 3;
    private static final int BUCKET = FluidType.BUCKET_VOLUME;
    // How often an endless body gets counted again, and how often an idle pump looks for new fluid
    private static final int RESCAN_INTERVAL = 6_000;
    private static final int IDLE_RESCAN_INTERVAL = 100;
    private static final int OUTPUT_RATE = 1_000;
    // How often the column below gets checked for fluids
    private static final int COLUMN_SCAN_INTERVAL = 20;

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
    private float pumpProgress;
    // The fluids in the column below, nearest first, and the one the player chose to pump
    private List<ColumnFluid> columnFluids;
    private @Nullable Fluid selectedFluid;
    private int columnScanTimer;

    public PumpBlockEntity(BlockPos blockPos, BlockState blockState) {
        super(IRMachines.PUMP, blockPos, blockState);
        this.addMachineEuStorage(EnergyHandlerImpl.NoDrain::new, this::onEuChanged);
        this.addChargingSlot(BATTERY_SLOT, ChargingSlot.ChargeMode.DECHARGE);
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
        this.columnFluids = List.of();
        this.addUpgradeItemHandler(UpgradeBlockEntity.DEFAULT_UPGRADE_SLOTS);
    }

    @Override
    public void tick() {
        if (this.level instanceof ServerLevel serverLevel) {
            if (--this.columnScanTimer <= 0) {
                this.columnScanTimer = COLUMN_SCAN_INTERVAL;
                this.updateColumn(serverLevel);
            }
            this.tickContainerFilling();
            this.pushFluid(serverLevel);
        }

        super.tick();
    }

    @Override
    protected void tickRecipe() {
        if (!(this.level instanceof ServerLevel serverLevel)) return;
        // Overclockers raise the increment, as they speed up the processing machines' progress
        int interval = Math.max(1, IRConfig.pumpInterval);
        this.pumpProgress += this.progressIncrement;
        if (this.pumpProgress < interval) return;
        // At most a bucket per tick, however many overclockers
        this.pumpProgress = Math.min(this.pumpProgress - interval, interval);

        boolean pumped = this.tryPump(serverLevel);
        this.setActive(pumped);
        if (pumped) {
            this.level.playSound(null, this.worldPosition, IRSoundEvents.MACHINE.get(), SoundSource.BLOCKS, 0.35f, 1f);
        }
    }

    private boolean tryPump(ServerLevel level) {
        IFluidHandler tank = this.getFluidHandler();
        if (tank.getTankCapacity(0) - tank.getFluidInTank(0).getAmount() < BUCKET) return false;
        int energy = this.getEnergyPerBucket();
        if (this.getEuStorage().forceDrainEnergy(energy, true) != energy) return false;

        Fluid source = this.selectedFluid;
        if (source == null || this.refreshIntake(level) == null) return false;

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
     * Energy for one bucket. As on the processing machines, each overclocker multiplies the energy per tick by its
     * energy multiplier and the time by its time multiplier, so a bucket costs both multipliers per overclocker
     */
    public int getEnergyPerBucket() {
        return Math.max(1, Math.round(IRConfig.pumpEnergyUsage * this.energyUsageMultiplier / this.progressIncrement));
    }

    /**
     * Lists the fluids in the column below and picks the nearest one if the player hasn't chosen yet. Also keeps the
     * status up to date while the pump can't run, for example without energy
     */
    private void updateColumn(ServerLevel level) {
        List<ColumnFluid> found = this.scanColumn(level);
        boolean changed = false;
        if (!found.equals(this.columnFluids)) {
            this.columnFluids = found;
            changed = true;
        }
        if (this.selectedFluid == null && !found.isEmpty()) {
            this.selectedFluid = found.getFirst().fluid();
            changed = true;
        }
        if (changed) {
            this.setChanged();
            this.updateData();
        }
        this.refreshIntake(level);
    }

    /**
     * The different fluids straight below the pump through any blocks, like a well, nearest first
     */
    private List<ColumnFluid> scanColumn(Level level) {
        List<ColumnFluid> found = new ArrayList<>();
        BlockPos.MutableBlockPos pos = this.worldPosition.below().mutable();
        for (int depth = 1; depth <= Math.max(1, IRConfig.pumpMaxDepth) && found.size() < MAX_LISTED_FLUIDS && !level.isOutsideBuildHeight(pos); depth++, pos.move(Direction.DOWN)) {
            FluidState fluidState = level.getFluidState(pos);
            if (fluidState.isEmpty()) continue;

            Fluid fluid = getSourceFluid(fluidState.getType());
            if (found.stream().noneMatch(entry -> entry.fluid() == fluid)) {
                found.add(new ColumnFluid(fluid, depth));
            }
        }
        return List.copyOf(found);
    }

    /**
     * The intake for the chosen fluid. Follows its body again when the intake moved, the fluid changed or the last
     * scan is old
     */
    private @Nullable BlockPos refreshIntake(ServerLevel level) {
        BlockPos intakePos = this.findIntake(level);
        if (intakePos == null) {
            this.forgetScan();
            this.setSourceState(SourceState.NONE, 0);
            return null;
        }
        if (!intakePos.equals(this.intake) || this.intakeFluid != this.selectedFluid || level.getGameTime() >= this.nextScanTime) {
            this.scan(level, intakePos, this.selectedFluid);
        }
        return intakePos;
    }

    /**
     * The first block of the chosen fluid straight below the pump, through any blocks
     */
    private @Nullable BlockPos findIntake(Level level) {
        if (this.selectedFluid == null) return null;

        BlockPos.MutableBlockPos pos = this.worldPosition.below().mutable();
        for (int depth = 1; depth <= Math.max(1, IRConfig.pumpMaxDepth) && !level.isOutsideBuildHeight(pos); depth++, pos.move(Direction.DOWN)) {
            FluidState fluidState = level.getFluidState(pos);
            if (!fluidState.isEmpty() && fluidState.getType().isSame(this.selectedFluid)) return pos.immutable();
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

    /**
     * The menu's fluid buttons: chooses the listed fluid at this index
     */
    public void selectListedFluid(int index) {
        if (index >= 0 && index < this.columnFluids.size()) {
            this.selectFluid(this.columnFluids.get(index).fluid());
        }
    }

    public void selectFluid(Fluid fluid) {
        Fluid source = getSourceFluid(fluid);
        if (source == this.selectedFluid) return;

        this.selectedFluid = source;
        // Look for the new fluid's intake and body right away, so the status follows
        this.forgetScan();
        if (this.level instanceof ServerLevel serverLevel) {
            this.refreshIntake(serverLevel);
        }
        this.setChanged();
        this.updateData();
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

    public List<ColumnFluid> getColumnFluids() {
        return this.columnFluids;
    }

    public @Nullable Fluid getSelectedFluid() {
        return this.selectedFluid;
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
        this.selectedFluid = tag.contains("selected_fluid") ? readFluid(tag.getString("selected_fluid")) : null;
        List<ColumnFluid> column = new ArrayList<>();
        for (Tag entry : tag.getList("column_fluids", Tag.TAG_COMPOUND)) {
            CompoundTag entryTag = (CompoundTag) entry;
            Fluid fluid = readFluid(entryTag.getString("fluid"));
            if (fluid != null) {
                column.add(new ColumnFluid(fluid, entryTag.getInt("depth")));
            }
        }
        this.columnFluids = List.copyOf(column);
    }

    @Override
    protected void saveData(CompoundTag tag, HolderLookup.Provider provider) {
        super.saveData(tag, provider);

        tag.putString("area", this.area.getName());
        tag.putString("source_state", this.sourceState.getName());
        tag.putInt("remaining_sources", this.remainingSources);
        if (this.selectedFluid != null) {
            tag.putString("selected_fluid", BuiltInRegistries.FLUID.getKey(this.selectedFluid).toString());
        }
        // Saved too so the menu on the client can list them
        ListTag column = new ListTag();
        for (ColumnFluid entry : this.columnFluids) {
            CompoundTag entryTag = new CompoundTag();
            entryTag.putString("fluid", BuiltInRegistries.FLUID.getKey(entry.fluid()).toString());
            entryTag.putInt("depth", entry.depth());
            column.add(entryTag);
        }
        tag.put("column_fluids", column);
    }

    private static @Nullable Fluid readFluid(String id) {
        ResourceLocation key = ResourceLocation.tryParse(id);
        if (key == null) return null;
        Fluid fluid = BuiltInRegistries.FLUID.get(key);
        return fluid == Fluids.EMPTY ? null : fluid;
    }

    /**
     * A fluid in the column below the pump, at the depth of its first block there (1 is right below)
     */
    public record ColumnFluid(Fluid fluid, int depth) {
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
