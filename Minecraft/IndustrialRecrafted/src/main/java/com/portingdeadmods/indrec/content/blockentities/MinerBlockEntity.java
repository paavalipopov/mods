package com.portingdeadmods.indrec.content.blockentities;

import com.portingdeadmods.indrec.content.menus.ChargingSlot;
import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.api.blockentities.UpgradeBlockEntity;
import com.portingdeadmods.indrec.content.blocks.MiningPipeBlock;
import com.portingdeadmods.indrec.content.items.electric.ScannerItem;
import com.portingdeadmods.indrec.handlers.energy.EnergyHandlerImpl;
import com.portingdeadmods.indrec.handlers.items.LimitedItemHandler;
import com.portingdeadmods.indrec.registries.IRBlocks;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import com.portingdeadmods.portingdeadlibs.utils.capabilities.HandlerUtils;
import it.unimi.dsi.fastutil.ints.IntOpenHashSet;
import it.unimi.dsi.fastutil.ints.IntSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.capabilities.BlockCapabilityCache;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import net.neoforged.neoforge.items.ItemHandlerHelper;
import net.neoforged.neoforge.items.ItemStackHandler;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.IntStream;

/**
 * IC2's Miner. It digs a shaft one block wide straight down and lays a Mining Pipe in every block it digs, so the
 * shaft is a column of pipes from the Miner to the tip, where it works. With a scanner it first mines the ores around
 * the tip on each layer: 5x5 with an OD Scanner, 9x9 with an OV Scanner. It keeps only ores; the rest of the shaft
 * is crushed. It stops at bedrock and at blocks that hold things, like chests. Without a drill it pulls the pipes back
 * up, filling the shaft with the blocks in its pipe slot if there are any. Ores go into its output slots and from
 * there into inventories on its sides and top.
 */
public class MinerBlockEntity extends MachineBlockEntity implements UpgradeBlockEntity {
    public static final int PIPE_SLOT = 0;
    public static final int DRILL_SLOT = 1;
    public static final int SCANNER_SLOT = 2;
    public static final int BATTERY_SLOT = 3;
    public static final int FIRST_OUTPUT_SLOT = 4;
    public static final int OUTPUT_SLOTS = 9;
    private static final List<Integer> OUTPUT_SLOT_LIST = IntStream.range(FIRST_OUTPUT_SLOT, FIRST_OUTPUT_SLOT + OUTPUT_SLOTS).boxed().toList();
    // How often the output goes into neighboring inventories
    private static final int PUSH_INTERVAL = 10;

    private final IItemHandler exposedItemHandler;
    private final List<BlockCapabilityCache<IItemHandler, Direction>> outputCaches;
    private float workProgress;
    private int pushTimer;
    // Pipes from the Miner down to the tip
    private int depth;
    private State state;

    public MinerBlockEntity(BlockPos blockPos, BlockState blockState) {
        super(IRMachines.MINER, blockPos, blockState);
        this.addMachineEuStorage(EnergyHandlerImpl.NoDrain::new, this::onEuChanged);
        this.addChargingSlot(BATTERY_SLOT, ChargingSlot.ChargeMode.DECHARGE);
        this.addItemHandler(HandlerUtils::newItemStackHandler, builder -> builder
                .slots(FIRST_OUTPUT_SLOT + OUTPUT_SLOTS)
                .onChange(this::onItemsChanged)
                .validator((slot, stack) -> switch (slot) {
                    // Pipes, or blocks to fill the shaft with
                    case PIPE_SLOT -> stack.getItem() instanceof BlockItem;
                    case DRILL_SLOT -> isDrill(stack);
                    case SCANNER_SLOT -> stack.getItem() instanceof ScannerItem;
                    case BATTERY_SLOT -> this.isValidChargingItem(stack);
                    // Only the Miner puts things into its output
                    default -> false;
                }));

        this.exposedItemHandler = new LimitedItemHandler(this.getItemHandler(),
                IntSet.of(PIPE_SLOT),
                new IntOpenHashSet(OUTPUT_SLOT_LIST),
                IntSet.of(DRILL_SLOT, SCANNER_SLOT, BATTERY_SLOT));
        this.outputCaches = new ArrayList<>();
        this.state = State.IDLE;
        this.addUpgradeItemHandler(UpgradeBlockEntity.DEFAULT_UPGRADE_SLOTS);
    }

    public static boolean isDrill(ItemStack stack) {
        return stack.is(IRItems.BASIC_DRILL.get()) || stack.is(IRItems.ADVANCED_DRILL.get()) || stack.is(IRItems.MINING_LASER.get());
    }

    private static int getDigTicks(ItemStack drill) {
        if (drill.is(IRItems.MINING_LASER.get())) return IRConfig.minerMiningLaserTicks;
        if (drill.is(IRItems.ADVANCED_DRILL.get())) return IRConfig.minerAdvancedDrillTicks;
        return IRConfig.minerBasicDrillTicks;
    }

    private static int getDigEnergy(ItemStack drill) {
        if (drill.is(IRItems.MINING_LASER.get())) return IRConfig.minerMiningLaserEnergyUsage;
        if (drill.is(IRItems.ADVANCED_DRILL.get())) return IRConfig.minerAdvancedDrillEnergyUsage;
        return IRConfig.minerBasicDrillEnergyUsage;
    }

    @Override
    public void tick() {
        if (this.level instanceof ServerLevel serverLevel && ++this.pushTimer >= PUSH_INTERVAL) {
            this.pushTimer = 0;
            this.pushOutput(serverLevel);
        }

        super.tick();
    }

    @Override
    protected void tickRecipe() {
        if (!(this.level instanceof ServerLevel level)) return;

        Step step = this.getNextStep(level);
        if (step.action() == Action.NONE) {
            this.stop(step.state());
            return;
        }

        // As on the processing machines, overclockers multiply the energy per tick and divide the time
        int energy = Math.max(1, Math.round(step.energy() * this.energyUsageMultiplier / this.progressIncrement));
        if (this.getEuStorage().getEnergyStored() < energy) {
            this.stop(State.NO_ENERGY);
            return;
        }

        this.setActive(true);
        this.setState(step.state());
        this.workProgress += this.progressIncrement;
        if (this.workProgress < Math.max(1, step.ticks())) return;

        State blocked = this.perform(level, step);
        if (blocked != null) {
            // Tries again next tick without starting over
            this.stop(blocked);
            return;
        }
        this.workProgress = 0;
        this.getEuStorage().forceDrainEnergy(energy, false);
    }

    private void stop(State state) {
        this.setActive(false);
        this.setState(state);
    }

    /**
     * What the Miner does next: pull a pipe up without a drill, otherwise mine an ore around the tip if its scanner
     * finds one, otherwise go a block deeper
     */
    private Step getNextStep(ServerLevel level) {
        this.depth = this.measureShaft(level);
        ItemStack drill = this.getItemHandler().getStackInSlot(DRILL_SLOT);
        if (drill.isEmpty()) {
            return this.depth == 0
                    ? Step.none(State.IDLE)
                    : new Step(Action.RETRACT, this.getTip(), IRConfig.minerPipeTicks, IRConfig.minerPipeEnergyUsage, State.RETRACTING);
        }

        if (this.depth > 0 && this.getItemHandler().getStackInSlot(SCANNER_SLOT).getItem() instanceof ScannerItem scanner) {
            BlockPos ore = this.findOre(level, scanner.getRadius());
            if (ore != null) {
                return new Step(Action.MINE_ORE, ore, getDigTicks(drill), getDigEnergy(drill), State.WORKING);
            }
        }

        BlockPos next = this.worldPosition.below(this.depth + 1);
        if (level.isOutsideBuildHeight(next)) return Step.none(State.DONE);
        BlockState nextState = level.getBlockState(next);
        // Bedrock and other blocks that can't be broken
        if (nextState.getDestroySpeed(level, next) < 0) return Step.none(State.DONE);
        if (level.getBlockEntity(next) != null) return Step.none(State.BLOCKED);
        if (!this.getItemHandler().getStackInSlot(PIPE_SLOT).is(IRBlocks.MINING_PIPE.get().asItem())) return Step.none(State.NO_PIPES);

        if (nextState.isAir() || nextState.canBeReplaced()) {
            // Air, fluids and plants only need a pipe
            return new Step(Action.LAY_PIPE, next, Math.min(IRConfig.minerPipeTicks, getDigTicks(drill)), IRConfig.minerPipeEnergyUsage, State.WORKING);
        }
        return new Step(Action.DIG, next, getDigTicks(drill), getDigEnergy(drill), State.WORKING);
    }

    private @Nullable State perform(ServerLevel level, Step step) {
        return switch (step.action()) {
            case DIG -> {
                State blocked = this.harvest(level, step.pos(), ScannerItem.isOre(level.getBlockState(step.pos())));
                yield blocked != null ? blocked : this.layPipe(level, step.pos());
            }
            case LAY_PIPE -> this.layPipe(level, step.pos());
            case MINE_ORE -> this.harvest(level, step.pos(), true);
            case RETRACT -> this.retract(level);
            case NONE -> null;
        };
    }

    /**
     * The first ore within the radius around the tip, on the tip's layer
     */
    private @Nullable BlockPos findOre(ServerLevel level, int radius) {
        BlockPos tip = this.getTip();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int dx = -radius; dx <= radius; dx++) {
            for (int dz = -radius; dz <= radius; dz++) {
                if (dx == 0 && dz == 0) continue;
                pos.set(tip.getX() + dx, tip.getY(), tip.getZ() + dz);
                if (!level.isLoaded(pos)) continue;

                BlockState state = level.getBlockState(pos);
                if (ScannerItem.isOre(state) && state.getDestroySpeed(level, pos) >= 0 && level.getBlockEntity(pos) == null) {
                    return pos.immutable();
                }
            }
        }
        return null;
    }

    /**
     * Removes a block, putting its drops into the output if it's kept. Its drops are what the drill would get
     */
    private @Nullable State harvest(ServerLevel level, BlockPos pos, boolean keepDrops) {
        if (!keepDrops) {
            level.destroyBlock(pos, false);
            return null;
        }

        BlockState state = level.getBlockState(pos);
        List<ItemStack> drops = Block.getDrops(state, level, pos, null, null, this.getItemHandler().getStackInSlot(DRILL_SLOT));
        if (!this.fitsInOutput(drops)) return State.OUTPUT_FULL;

        level.destroyBlock(pos, false);
        IItemHandlerModifiable handler = (IItemHandlerModifiable) this.getItemHandler();
        for (ItemStack drop : drops) {
            this.forceInsertItem(handler, OUTPUT_SLOT_LIST, drop.copy(), false, this::onItemsChanged);
        }
        return null;
    }

    private boolean fitsInOutput(List<ItemStack> stacks) {
        ItemStackHandler output = new ItemStackHandler(OUTPUT_SLOTS);
        for (int i = 0; i < OUTPUT_SLOTS; i++) {
            output.setStackInSlot(i, this.getItemHandler().getStackInSlot(FIRST_OUTPUT_SLOT + i).copy());
        }
        for (ItemStack stack : stacks) {
            if (!ItemHandlerHelper.insertItem(output, stack.copy(), false).isEmpty()) return false;
        }
        return true;
    }

    /**
     * Lays a pipe at the new tip, a block below the old one
     */
    private @Nullable State layPipe(ServerLevel level, BlockPos pos) {
        if (!this.getItemHandler().getStackInSlot(PIPE_SLOT).is(IRBlocks.MINING_PIPE.get().asItem())) return State.NO_PIPES;

        this.getItemHandler().extractItem(PIPE_SLOT, 1, false);
        level.setBlockAndUpdate(pos, IRBlocks.MINING_PIPE.get().defaultBlockState().setValue(MiningPipeBlock.TIP, true));
        this.setTipShape(level, this.depth, false);
        this.depth++;
        this.setChanged();
        this.updateData();
        return null;
    }

    /**
     * Takes the tip's pipe back. It goes into the pipe slot, or into the output while the pipe slot holds blocks to
     * fill the shaft with
     */
    private @Nullable State retract(ServerLevel level) {
        ItemStack pipe = new ItemStack(IRBlocks.MINING_PIPE.get());
        ItemStack slotStack = this.getItemHandler().getStackInSlot(PIPE_SLOT);
        boolean filling = !slotStack.isEmpty() && !slotStack.is(pipe.getItem()) && slotStack.getItem() instanceof BlockItem;
        IItemHandlerModifiable handler = (IItemHandlerModifiable) this.getItemHandler();

        List<Integer> target = filling ? OUTPUT_SLOT_LIST : List.of(PIPE_SLOT);
        if (!this.forceInsertItem(handler, target, pipe.copy(), true, this::onItemsChanged).isEmpty()) {
            target = OUTPUT_SLOT_LIST;
            if (filling || !this.forceInsertItem(handler, target, pipe.copy(), true, this::onItemsChanged).isEmpty()) {
                return State.OUTPUT_FULL;
            }
        }

        BlockState fill = Blocks.AIR.defaultBlockState();
        if (filling) {
            fill = ((BlockItem) slotStack.getItem()).getBlock().defaultBlockState();
            this.getItemHandler().extractItem(PIPE_SLOT, 1, false);
        }
        level.setBlockAndUpdate(this.getTip(), fill);
        this.forceInsertItem(handler, target, pipe, false, this::onItemsChanged);
        this.depth--;
        this.setTipShape(level, this.depth, true);
        this.setChanged();
        this.updateData();
        return null;
    }

    private void setTipShape(Level level, int depth, boolean tip) {
        if (depth <= 0) return;
        BlockPos pos = this.worldPosition.below(depth);
        BlockState state = level.getBlockState(pos);
        if (state.is(IRBlocks.MINING_PIPE.get()) && state.getValue(MiningPipeBlock.TIP) != tip) {
            level.setBlockAndUpdate(pos, state.setValue(MiningPipeBlock.TIP, tip));
        }
    }

    private BlockPos getTip() {
        return this.worldPosition.below(this.depth);
    }

    /**
     * How many pipes go down from the Miner. The known depth holds as long as the pipes end there; a player may
     * have broken or placed pipes since
     */
    private int measureShaft(Level level) {
        if (this.isShaftEnd(level, this.depth)) return this.depth;

        int depth = 0;
        BlockPos.MutableBlockPos pos = this.worldPosition.below().mutable();
        while (!level.isOutsideBuildHeight(pos) && level.getBlockState(pos).is(IRBlocks.MINING_PIPE.get())) {
            depth++;
            pos.move(Direction.DOWN);
        }
        return depth;
    }

    private boolean isShaftEnd(Level level, int depth) {
        BlockPos below = this.worldPosition.below(depth + 1);
        boolean endsHere = level.isOutsideBuildHeight(below) || !level.getBlockState(below).is(IRBlocks.MINING_PIPE.get());
        return endsHere && (depth == 0 || level.getBlockState(this.worldPosition.below(depth)).is(IRBlocks.MINING_PIPE.get()));
    }

    private void pushOutput(ServerLevel level) {
        if (this.outputCaches.isEmpty()) {
            for (Direction direction : Direction.values()) {
                // The shaft is below
                if (direction == Direction.DOWN) continue;
                this.outputCaches.add(BlockCapabilityCache.create(Capabilities.ItemHandler.BLOCK, level, this.worldPosition.relative(direction), direction.getOpposite()));
            }
        }

        IItemHandler handler = this.getItemHandler();
        for (BlockCapabilityCache<IItemHandler, Direction> cache : this.outputCaches) {
            IItemHandler target = cache.getCapability();
            if (target == null) continue;

            for (int slot : OUTPUT_SLOT_LIST) {
                ItemStack stack = handler.getStackInSlot(slot);
                if (stack.isEmpty()) continue;

                ItemStack rest = ItemHandlerHelper.insertItem(target, stack.copy(), false);
                if (rest.getCount() < stack.getCount()) {
                    handler.extractItem(slot, stack.getCount() - rest.getCount(), false);
                }
            }
        }
    }

    private void setState(State state) {
        if (this.state != state) {
            this.state = state;
            this.setChanged();
            this.updateData();
        }
    }

    public State getState() {
        return this.state;
    }

    public int getDepth() {
        return this.depth;
    }

    @Override
    public IItemHandler getItemHandlerOnSide(Direction direction) {
        return this.exposedItemHandler;
    }

    @Override
    protected void loadData(CompoundTag tag, HolderLookup.Provider provider) {
        super.loadData(tag, provider);

        this.depth = tag.getInt("depth");
        this.state = State.byName(tag.getString("state"));
    }

    @Override
    protected void saveData(CompoundTag tag, HolderLookup.Provider provider) {
        super.saveData(tag, provider);

        tag.putInt("depth", this.depth);
        tag.putString("state", this.state.getName());
    }

    public enum State {
        IDLE("idle"),
        WORKING("working"),
        RETRACTING("retracting"),
        NO_ENERGY("no_energy"),
        NO_PIPES("no_pipes"),
        OUTPUT_FULL("output_full"),
        BLOCKED("blocked"),
        DONE("done");

        private final String name;

        State(String name) {
            this.name = name;
        }

        public String getName() {
            return this.name;
        }

        public static State byName(String name) {
            for (State state : values()) {
                if (state.name.equals(name)) return state;
            }
            return IDLE;
        }
    }

    private enum Action {
        NONE,
        DIG,
        LAY_PIPE,
        MINE_ORE,
        RETRACT
    }

    private record Step(Action action, @Nullable BlockPos pos, int ticks, int energy, State state) {
        private static Step none(State state) {
            return new Step(Action.NONE, null, 0, 0, state);
        }
    }
}
