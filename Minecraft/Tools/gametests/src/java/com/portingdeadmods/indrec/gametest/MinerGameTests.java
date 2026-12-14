package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.content.blockentities.MinerBlockEntity;
import com.portingdeadmods.indrec.content.blocks.MiningPipeBlock;
import com.portingdeadmods.indrec.registries.IRBlocks;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Miner tests in the empty pump test structure. They use the Mining Laser, which digs a block every 2 ticks
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class MinerGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 200)
    public static void minerDigsToBedrockAndKeepsOnlyOres(GameTestHelper helper) {
        // A column of stone with coal ore in it, on bedrock
        helper.setBlock(new BlockPos(3, 0, 3), Blocks.BEDROCK);
        for (int y = 1; y <= 8; y++) {
            helper.setBlock(new BlockPos(3, y, 3), y == 4 ? Blocks.COAL_ORE : Blocks.STONE);
        }
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(3, 9, 3), laser(), null, 20);

        helper.succeedWhen(() -> {
            helper.assertTrue(miner.getState() == MinerBlockEntity.State.DONE, "State: " + miner.getState());
            helper.assertTrue(miner.getDepth() == 8, "Depth: " + miner.getDepth());
            for (int y = 1; y <= 8; y++) {
                BlockState state = helper.getBlockState(new BlockPos(3, y, 3));
                helper.assertTrue(state.is(IRBlocks.MINING_PIPE.get()) && state.getValue(MiningPipeBlock.TIP) == (y == 1), "At y " + y + ": " + state);
            }
            helper.assertBlockPresent(Blocks.BEDROCK, new BlockPos(3, 0, 3));
            int pipesLeft = miner.getItemHandler().getStackInSlot(MinerBlockEntity.PIPE_SLOT).getCount();
            helper.assertTrue(pipesLeft == 12, pipesLeft + " pipes left instead of 12");
            List<ItemStack> output = output(miner);
            helper.assertTrue(output.size() == 1 && output.getFirst().is(Items.COAL), "Kept something besides the coal: " + output);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200)
    public static void minerMinesOresWithinItsScannersRange(GameTestHelper helper) {
        helper.setBlock(new BlockPos(5, 0, 5), Blocks.BEDROCK);
        for (int y = 1; y <= 3; y++) {
            helper.setBlock(new BlockPos(5, y, 5), Blocks.STONE);
        }
        // On the shaft's second layer: one ore 2 blocks away, inside the OD Scanner's 5x5, and one 3 away, outside
        helper.setBlock(new BlockPos(7, 2, 5), Blocks.IRON_ORE);
        helper.setBlock(new BlockPos(8, 2, 5), Blocks.IRON_ORE);
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(5, 4, 5), laser(), new ItemStack(IRItems.OD_SCANNER.get()), 10);

        helper.succeedWhen(() -> {
            helper.assertTrue(miner.getState() == MinerBlockEntity.State.DONE, "State: " + miner.getState());
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(7, 2, 5));
            helper.assertBlockPresent(Blocks.IRON_ORE, new BlockPos(8, 2, 5));
            List<ItemStack> output = output(miner);
            helper.assertTrue(output.size() == 1 && output.getFirst().is(Items.RAW_IRON), "Output: " + output);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200)
    public static void minerPullsItsPipesBackUp(GameTestHelper helper) {
        shaft(helper, 3, 3, 5);
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(3, 6, 3), ItemStack.EMPTY, null, 0);

        helper.succeedWhen(() -> {
            helper.assertTrue(miner.getDepth() == 0 && miner.getState() == MinerBlockEntity.State.IDLE, "Depth " + miner.getDepth() + ", state " + miner.getState());
            for (int y = 1; y <= 5; y++) {
                helper.assertBlockPresent(Blocks.AIR, new BlockPos(3, y, 3));
            }
            ItemStack pipes = miner.getItemHandler().getStackInSlot(MinerBlockEntity.PIPE_SLOT);
            helper.assertTrue(pipes.is(IRBlocks.MINING_PIPE.get().asItem()) && pipes.getCount() == 5, "Pipe slot: " + pipes);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200)
    public static void minerFillsTheShaftWhileRetracting(GameTestHelper helper) {
        shaft(helper, 3, 3, 5);
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(3, 6, 3), ItemStack.EMPTY, null, 0);
        miner.getItemHandler().insertItem(MinerBlockEntity.PIPE_SLOT, new ItemStack(Items.COBBLESTONE, 5), false);

        helper.succeedWhen(() -> {
            helper.assertTrue(miner.getDepth() == 0, "Depth: " + miner.getDepth());
            for (int y = 1; y <= 5; y++) {
                helper.assertBlockPresent(Blocks.COBBLESTONE, new BlockPos(3, y, 3));
            }
            List<ItemStack> output = output(miner);
            helper.assertTrue(output.size() == 1 && output.getFirst().is(IRBlocks.MINING_PIPE.get().asItem()) && output.getFirst().getCount() == 5, "Output: " + output);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void minerStopsAtChests(GameTestHelper helper) {
        helper.setBlock(new BlockPos(3, 1, 3), Blocks.CHEST);
        helper.setBlock(new BlockPos(3, 2, 3), Blocks.STONE);
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(3, 3, 3), laser(), null, 10);

        helper.succeedWhen(() -> {
            helper.assertTrue(miner.getState() == MinerBlockEntity.State.BLOCKED && miner.getDepth() == 1, "State " + miner.getState() + ", depth " + miner.getDepth());
            helper.assertBlockPresent(Blocks.CHEST, new BlockPos(3, 1, 3));
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void minerPutsOresIntoAChest(GameTestHelper helper) {
        MinerBlockEntity miner = placeMiner(helper, new BlockPos(3, 1, 3), ItemStack.EMPTY, null, 0);
        helper.setBlock(new BlockPos(3, 2, 3), Blocks.CHEST);
        ((IItemHandlerModifiable) miner.getItemHandler()).setStackInSlot(MinerBlockEntity.FIRST_OUTPUT_SLOT, new ItemStack(Items.RAW_IRON, 5));
        ChestBlockEntity chest = helper.getBlockEntity(new BlockPos(3, 2, 3));

        helper.succeedWhen(() -> {
            int rawIron = 0;
            for (int i = 0; i < chest.getContainerSize(); i++) {
                if (chest.getItem(i).is(Items.RAW_IRON)) rawIron += chest.getItem(i).getCount();
            }
            helper.assertTrue(rawIron == 5, "The chest above has " + rawIron + " raw iron");
        });
    }

    private static ItemStack laser() {
        return new ItemStack(IRItems.MINING_LASER.get());
    }

    private static MinerBlockEntity placeMiner(GameTestHelper helper, BlockPos pos, ItemStack drill, @Nullable ItemStack scanner, int pipes) {
        helper.setBlock(pos, IRMachines.MINER.getBlock());
        MinerBlockEntity miner = helper.getBlockEntity(pos);
        miner.getEuStorage().setEnergyStored(10_000);
        IItemHandler handler = miner.getItemHandler();
        if (!drill.isEmpty()) {
            helper.assertTrue(handler.insertItem(MinerBlockEntity.DRILL_SLOT, drill, false).isEmpty(), "The drill slot refused " + drill);
        }
        if (scanner != null) {
            helper.assertTrue(handler.insertItem(MinerBlockEntity.SCANNER_SLOT, scanner, false).isEmpty(), "The scanner slot refused " + scanner);
        }
        if (pipes > 0) {
            handler.insertItem(MinerBlockEntity.PIPE_SLOT, new ItemStack(IRBlocks.MINING_PIPE.get(), pipes), false);
        }
        return miner;
    }

    /**
     * Pipes at y 1 to depth, the tip at the bottom
     */
    private static void shaft(GameTestHelper helper, int x, int z, int depth) {
        for (int y = 1; y <= depth; y++) {
            helper.setBlock(new BlockPos(x, y, z), IRBlocks.MINING_PIPE.get().defaultBlockState().setValue(MiningPipeBlock.TIP, y == 1));
        }
    }

    private static List<ItemStack> output(MinerBlockEntity miner) {
        List<ItemStack> stacks = new ArrayList<>();
        for (int i = 0; i < MinerBlockEntity.OUTPUT_SLOTS; i++) {
            ItemStack stack = miner.getItemHandler().getStackInSlot(MinerBlockEntity.FIRST_OUTPUT_SLOT + i);
            if (!stack.isEmpty()) stacks.add(stack);
        }
        return stacks;
    }
}
