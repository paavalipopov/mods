package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IRCapabilities;
import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.registries.IRDataComponents;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Active batteries charge what the player carries and wears, but never other batteries. A Charge Pad only gives the
 * energy it holds
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class BatteryGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void activeBatteriesChargeHeldItemsAndArmor(GameTestHelper helper) {
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        Inventory inventory = player.getInventory();
        inventory.selected = 0;
        inventory.items.set(0, energyItem(IRItems.BASIC_DRILL, 0, false));
        inventory.items.set(5, energyItem(IRItems.ENERGY_CRYSTAL, 1_000_000, true));
        inventory.offhand.set(0, energyItem(IRItems.BASIC_CHAINSAW, 0, false));
        inventory.armor.set(EquipmentSlot.CHEST.getIndex(), energyItem(IRItems.NANO_CHESTPLATE, 0, false));
        helper.onEachTick(inventory::tick);

        helper.runAfterDelay(10, () -> {
            helper.assertTrue(energy(inventory.items.get(0)) > 0, "The held drill got no energy");
            helper.assertTrue(energy(inventory.offhand.get(0)) > 0, "The chainsaw in the offhand got no energy");
            helper.assertTrue(energy(inventory.armor.get(EquipmentSlot.CHEST.getIndex())) > 0, "The worn Nano Chestplate got no energy");
            helper.succeed();
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void batteriesDoNotChargeOtherBatteries(GameTestHelper helper) {
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        Inventory inventory = player.getInventory();
        // Different tiers, so energy passed back and forth doesn't cancel out
        ItemStack crystal = energyItem(IRItems.ENERGY_CRYSTAL, 500_000, true);
        ItemStack battery = energyItem(IRItems.REDSTONE_BATTERY, 5_000, true);
        ItemStack empty = energyItem(IRItems.REDSTONE_BATTERY, 0, false);
        inventory.items.set(0, crystal);
        inventory.items.set(1, battery);
        inventory.items.set(9, empty);
        helper.onEachTick(inventory::tick);

        helper.runAfterDelay(10, () -> {
            helper.assertTrue(energy(crystal) == 500_000 && energy(battery) == 5_000,
                    "Two active batteries passed energy between them: " + energy(crystal) + " and " + energy(battery));
            helper.assertTrue(energy(empty) == 0, "An active battery charged an inactive one");
            helper.succeed();
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void chargePadsOnlyGiveTheEnergyTheyHold(GameTestHelper helper) {
        BlockPos padPos = new BlockPos(3, 1, 3);
        helper.setBlock(padPos, IRMachines.CHARGE_PAD.getBlock());
        MachineBlockEntity pad = helper.getBlockEntity(padPos);
        pad.getEuStorage().setEnergyStored(1_000);

        // A server mock player can't join here: Transport-Lib sends it a payload the mock connection refuses
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        Vec3 above = Vec3.atBottomCenterOf(helper.absolutePos(padPos.above()));
        player.moveTo(above.x, above.y, above.z);
        player.setItemSlot(EquipmentSlot.CHEST, energyItem(IRItems.NANO_CHESTPLATE, 0, false));
        helper.getLevel().addFreshEntity(player);

        helper.runAfterDelay(10, () -> {
            int charged = energy(player.getItemBySlot(EquipmentSlot.CHEST));
            int left = pad.getEuStorage().getEnergyStored();
            player.discard();
            helper.assertTrue(charged == 1_000 && left == 0, "The pad held 1000 EU, but gave " + charged + " and kept " + left);
            helper.succeed();
        });
    }

    private static ItemStack energyItem(ItemLike item, int energy, boolean active) {
        ItemStack stack = new ItemStack(item);
        stack.getCapability(IRCapabilities.ENERGY_ITEM).setEnergyStored(energy);
        if (active) {
            stack.set(IRDataComponents.ACTIVE, true);
        }
        return stack;
    }

    private static int energy(ItemStack stack) {
        return stack.getCapability(IRCapabilities.ENERGY_ITEM).getEnergyStored();
    }
}
