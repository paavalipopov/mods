package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * IndustrialCraft 2's tier rule: blocks take energy of their own tier and any lower one, tolerate one tier above and
 * burn from two tiers above. Battery slots follow the same rule
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class EnergyTierGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void lowEnergyChargesABasicEnergyStorageUnit(GameTestHelper helper) {
        MachineBlockEntity batteryBox = placeFacingEast(helper, new BlockPos(3, 1, 3), IRMachines.BATTERY_BOX.getBlock(), 4_000);
        MachineBlockEntity storageUnit = placeFacingEast(helper, new BlockPos(4, 1, 3), IRMachines.BASIC_ENERGY_STORAGE_UNIT.getBlock(), 0);

        helper.succeedWhen(() -> {
            int stored = storageUnit.getEuStorage().getEnergyStored();
            helper.assertTrue(stored > 0, "The High Basic Energy Storage Unit took no Low energy from the Battery Box");
            helper.assertTrue(!storageUnit.isBurnt() && !batteryBox.isBurnt(), "Something burnt");
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 100)
    public static void highEnergyStillBurnsLowMachines(GameTestHelper helper) {
        placeFacingEast(helper, new BlockPos(3, 1, 3), IRMachines.BASIC_ENERGY_STORAGE_UNIT.getBlock(), 10_000);
        helper.setBlock(new BlockPos(4, 1, 3), IRMachines.ELECTRIC_FURNACE.getBlock());
        MachineBlockEntity furnace = helper.getBlockEntity(new BlockPos(4, 1, 3));

        helper.succeedWhen(() -> helper.assertTrue(furnace.isBurnt(), "A Low Electric Furnace took High energy without burning"));
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 20)
    public static void batterySlotsFollowTheTierRule(GameTestHelper helper) {
        MachineBlockEntity storageUnit = placeFacingEast(helper, new BlockPos(3, 1, 3), IRMachines.BASIC_ENERGY_STORAGE_UNIT.getBlock(), 0);
        MachineBlockEntity batteryBox = placeFacingEast(helper, new BlockPos(5, 1, 3), IRMachines.BATTERY_BOX.getBlock(), 0);

        // A lower tier item is fine, one two tiers above isn't
        helper.assertTrue(storageUnit.getItemHandler().insertItem(0, new ItemStack(IRItems.REDSTONE_BATTERY.get()), true).isEmpty(),
                "A High Basic Energy Storage Unit refuses a Low RE Battery");
        helper.assertTrue(!batteryBox.getItemHandler().insertItem(0, new ItemStack(IRItems.ENERGY_CRYSTAL.get()), true).isEmpty(),
                "A Low Battery Box takes a High Energy Crystal");
        helper.succeed();
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 400)
    public static void burntMachinesStopBurningAfterAWhile(GameTestHelper helper) {
        helper.setBlock(new BlockPos(3, 1, 3), IRMachines.ELECTRIC_FURNACE.getBlock());
        MachineBlockEntity furnace = helper.getBlockEntity(new BlockPos(3, 1, 3));
        furnace.setBurnt(true);
        helper.assertTrue(furnace.isBurning(), "A machine that just burnt isn't in flames");

        helper.runAfterDelay(MachineBlockEntity.BURNING_TICKS + 1, () -> {
            helper.assertTrue(furnace.isBurnt() && !furnace.isBurning(), "Still in flames, or no longer burnt, after " + MachineBlockEntity.BURNING_TICKS + " ticks");
            helper.succeed();
        });
    }

    private static MachineBlockEntity placeFacingEast(GameTestHelper helper, BlockPos pos, Block block, int energy) {
        helper.setBlock(pos, block.defaultBlockState().setValue(BlockStateProperties.FACING, Direction.EAST));
        MachineBlockEntity machine = helper.getBlockEntity(pos);
        machine.getEuStorage().setEnergyStored(energy);
        return machine;
    }
}
