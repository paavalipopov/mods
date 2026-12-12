package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.content.blockentities.PumpBlockEntity;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.material.Fluids;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Pump tests in an empty 36x24x36 structure. Pools sit in stone basins; the ground below the structure is stone.
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class PumpGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 400)
    public static void pumpDrainsFarthestBlocksFirst(GameTestHelper helper) {
        lavaBasin(helper, 2, 2, 4, 4, 2);
        PumpBlockEntity pump = placePump(helper, new BlockPos(3, 3, 3), 4_000, true);

        helper.succeedWhen(() -> {
            assertTank(helper, pump, 8_000);
            int left = countSources(helper, 2, 2, 4, 4, 2);
            helper.assertTrue(left == 10, "Expected 10 lava sources left, found " + left);
            helper.assertTrue(isSource(helper, new BlockPos(3, 2, 3)), "The intake was drained before farther blocks");
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 300)
    public static void pumpKeepsEndlessPools(GameTestHelper helper) {
        // 17 x 17 x 15 = 4335 sources, more than the default threshold of 4096
        lavaBasin(helper, 1, 1, 17, 17, 15);
        PumpBlockEntity pump = placePump(helper, new BlockPos(9, 16, 9), 4_000, true);

        helper.succeedWhen(() -> {
            int amount = pump.getFluidHandler().getFluidInTank(0).getAmount();
            helper.assertTrue(amount >= 3_000, "Pumped " + amount + " mB, expected at least 3000");
            helper.assertTrue(pump.getSourceState() == PumpBlockEntity.SourceState.ENDLESS, "Pool not seen as endless: " + pump.getSourceState());
            int left = countSources(helper, 1, 1, 17, 17, 15);
            helper.assertTrue(left == 4_335, "Blocks were removed: " + left + " sources left of 4335");
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 400)
    public static void pumpDrainsOnlyItsOwnChunk(GameTestHelper helper) {
        int border = lastColumnOfChunk(helper);
        // A strip with 3 sources in the pump's chunk and 3 in the next one
        lavaBasin(helper, border - 2, 16, border + 3, 16, 1);
        PumpBlockEntity pump = placePump(helper, new BlockPos(border - 1, 2, 16), 4_000, false);

        helper.succeedWhen(() -> {
            helper.assertTrue(pump.getSourceState() == PumpBlockEntity.SourceState.DRAINED, "Not drained yet: " + pump.getSourceState());
            assertTank(helper, pump, 3_000);
            int inside = countSources(helper, border - 2, 16, border, 16, 1);
            int outside = countSources(helper, border + 1, 16, border + 3, 16, 1);
            helper.assertTrue(inside == 0 && outside == 3, "Expected 0 sources in the chunk and 3 outside, found " + inside + " and " + outside);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 400)
    public static void pumpDrainsThreeByThreeChunks(GameTestHelper helper) {
        int border = lastColumnOfChunk(helper);
        lavaBasin(helper, border - 2, 16, border + 3, 16, 1);
        PumpBlockEntity pump = placePump(helper, new BlockPos(border - 1, 2, 16), 4_000, true);

        helper.succeedWhen(() -> {
            assertTank(helper, pump, 6_000);
            int left = countSources(helper, border - 2, 16, border + 3, 16, 1);
            helper.assertTrue(left == 0, "Expected the whole strip drained, " + left + " sources left");
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200)
    public static void pumpNeedsEnergy(GameTestHelper helper) {
        lavaBasin(helper, 2, 2, 4, 4, 1);
        PumpBlockEntity pump = placePump(helper, new BlockPos(3, 2, 3), 0, true);

        helper.runAfterDelay(100, () -> {
            assertTank(helper, pump, 0);
            helper.assertTrue(countSources(helper, 2, 2, 4, 4, 1) == 9, "Lava was removed without energy");
            helper.succeed();
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 400)
    public static void pumpRunsOnAGeothermalGenerator(GameTestHelper helper) {
        lavaBasin(helper, 2, 2, 6, 6, 2);
        BlockPos pumpPos = new BlockPos(4, 3, 4);
        // Enough energy for one bucket; the generator next to it has to power the rest
        PumpBlockEntity pump = placePump(helper, pumpPos, IRConfig.pumpEnergyUsage, true);
        helper.setBlock(pumpPos.east(), IRMachines.GEOTHERMAL_GENERATOR.getBlock());

        helper.succeedWhen(() -> {
            int pumped = 50 - countSources(helper, 2, 2, 6, 6, 2);
            helper.assertTrue(pumped >= 4, "Pumped only " + pumped + " buckets");
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void pumpFillsBuckets(GameTestHelper helper) {
        PumpBlockEntity pump = placePump(helper, new BlockPos(3, 1, 3), 0, false);
        pump.getFluidHandler().fill(new FluidStack(Fluids.LAVA, 2_000), IFluidHandler.FluidAction.EXECUTE);
        pump.getItemHandler().insertItem(PumpBlockEntity.INPUT_SLOT, new ItemStack(Items.BUCKET, 2), false);

        // Lava buckets don't stack, so the second bucket waits for the output slot
        helper.succeedWhen(() -> {
            ItemStack output = pump.getItemHandler().getStackInSlot(PumpBlockEntity.OUTPUT_SLOT);
            ItemStack input = pump.getItemHandler().getStackInSlot(PumpBlockEntity.INPUT_SLOT);
            helper.assertTrue(output.is(Items.LAVA_BUCKET) && output.getCount() == 1, "Expected a lava bucket in the output, got " + output);
            helper.assertTrue(input.is(Items.BUCKET) && input.getCount() == 1, "Expected one empty bucket left, got " + input);
            assertTank(helper, pump, 1_000);
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void pumpRefusesFluidFromOutside(GameTestHelper helper) {
        BlockPos pumpPos = new BlockPos(3, 1, 3);
        placePump(helper, pumpPos, 0, false);
        IFluidHandler exposed = helper.getLevel().getCapability(Capabilities.FluidHandler.BLOCK, helper.absolutePos(pumpPos), Direction.UP);
        helper.assertTrue(exposed != null, "The pump exposes no fluid handler");
        int filled = exposed.fill(new FluidStack(Fluids.WATER, 1_000), IFluidHandler.FluidAction.EXECUTE);
        helper.assertTrue(filled == 0, "Pipes could fill the pump: " + filled + " mB");
        helper.succeed();
    }

    /**
     * Fills x0..x1, z0..z1, y 1..depth with lava, with a stone floor and walls around it
     */
    private static void lavaBasin(GameTestHelper helper, int x0, int z0, int x1, int z1, int depth) {
        for (int x = x0 - 1; x <= x1 + 1; x++) {
            for (int z = z0 - 1; z <= z1 + 1; z++) {
                helper.setBlock(new BlockPos(x, 0, z), Blocks.STONE);
                boolean wall = x < x0 || x > x1 || z < z0 || z > z1;
                for (int y = 1; y <= depth; y++) {
                    helper.setBlock(new BlockPos(x, y, z), wall ? Blocks.STONE : Blocks.LAVA);
                }
            }
        }
    }

    private static PumpBlockEntity placePump(GameTestHelper helper, BlockPos pos, int energy, boolean threeByThree) {
        helper.setBlock(pos, IRMachines.PUMP.getBlock());
        PumpBlockEntity pump = helper.getBlockEntity(pos);
        pump.getEuStorage().setEnergyStored(energy);
        if (threeByThree) {
            pump.cycleArea();
        }
        return pump;
    }

    /**
     * The relative x of the last column of the chunk that holds relative x 16, between 16 and 31
     */
    private static int lastColumnOfChunk(GameTestHelper helper) {
        BlockPos absolute = helper.absolutePos(new BlockPos(16, 0, 16));
        int lastX = SectionPos.sectionToBlockCoord(SectionPos.blockToSectionCoord(absolute.getX())) + 15;
        return 16 + lastX - absolute.getX();
    }

    private static boolean isSource(GameTestHelper helper, BlockPos pos) {
        return helper.getLevel().getFluidState(helper.absolutePos(pos)).isSource();
    }

    private static int countSources(GameTestHelper helper, int x0, int z0, int x1, int z1, int depth) {
        int sources = 0;
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                for (int y = 1; y <= depth; y++) {
                    if (isSource(helper, new BlockPos(x, y, z))) sources++;
                }
            }
        }
        return sources;
    }

    private static void assertTank(GameTestHelper helper, PumpBlockEntity pump, int amount) {
        int stored = pump.getFluidHandler().getFluidInTank(0).getAmount();
        helper.assertTrue(stored == amount, "Expected " + amount + " mB in the tank, found " + stored);
    }
}
