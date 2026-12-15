package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IRCapabilities;
import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.api.energy.EnergyHandler;
import com.portingdeadmods.indrec.content.blockentities.EnergyStorageBlockEntity;
import com.portingdeadmods.indrec.content.items.electric.BatteryItem;
import com.portingdeadmods.indrec.content.menus.BatteryBoxMenu;
import com.portingdeadmods.indrec.content.menus.ChargingSlot;
import com.portingdeadmods.indrec.registries.IRDataComponents;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import net.neoforged.neoforge.items.IItemHandler;

/**
 * Active batteries charge what the player carries and wears, but never other batteries. Empty batteries stack, and
 * a stack takes no charge. Battery slots work once per tick, screen or not. A Charge Pad only gives the energy it holds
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

    @GameTest(template = TEMPLATE)
    public static void emptyBatteriesStack(GameTestHelper helper) {
        ItemStack fresh = IRItems.REDSTONE_BATTERY.toStack();
        ItemStack used = IRItems.REDSTONE_BATTERY.toStack();
        helper.assertTrue(fresh.getMaxStackSize() == BatteryItem.EMPTY_STACK_SIZE, "An empty battery stacks to " + fresh.getMaxStackSize());

        EnergyHandler energy = used.getCapability(IRCapabilities.ENERGY_ITEM);
        energy.fillEnergy(100, false);
        helper.assertTrue(used.getMaxStackSize() == 1, "A charged battery stacks to " + used.getMaxStackSize());
        helper.assertFalse(ItemStack.isSameItemSameComponents(fresh, used), "A charged battery stacks with an empty one");
        energy.forceDrainEnergy(100, false);
        helper.assertTrue(ItemStack.isSameItemSameComponents(fresh, used), "A drained battery doesn't stack with a new one");

        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        player.setShiftKeyDown(true);
        player.setItemInHand(InteractionHand.MAIN_HAND, used);
        used.use(helper.getLevel(), player, InteractionHand.MAIN_HAND);
        helper.assertFalse(ItemStack.isSameItemSameComponents(fresh, used), "An active battery stacks with an inactive one");
        used.use(helper.getLevel(), player, InteractionHand.MAIN_HAND);
        helper.assertTrue(ItemStack.isSameItemSameComponents(fresh, used), "A battery switched on and off doesn't stack with a new one");

        // Older builds saved a switched off battery as false
        ItemStack old = IRItems.REDSTONE_BATTERY.toStack();
        old.set(IRDataComponents.ACTIVE, false);
        player.getInventory().items.set(1, old);
        player.getInventory().tick();
        helper.assertTrue(ItemStack.isSameItemSameComponents(fresh, old), "An old switched off battery doesn't stack with a new one");

        Inventory inventory = helper.makeMockPlayer(GameType.SURVIVAL).getInventory();
        inventory.add(IRItems.REDSTONE_BATTERY.toStack(40));
        inventory.add(IRItems.REDSTONE_BATTERY.toStack(30));
        inventory.add(energyItem(IRItems.REDSTONE_BATTERY, 100, false));
        helper.assertTrue(inventory.items.get(0).getCount() == 64 && inventory.items.get(1).getCount() == 6 && energy(inventory.items.get(2)) == 100,
                "Batteries landed as " + inventory.items.get(0).getCount() + ", " + inventory.items.get(1).getCount() + " and " + inventory.items.get(2));
        helper.succeed();
    }

    @GameTest(template = TEMPLATE)
    public static void stackedBatteriesTakeNoCharge(GameTestHelper helper) {
        ItemStack stack = IRItems.REDSTONE_BATTERY.toStack(2);
        EnergyHandler energy = stack.getCapability(IRCapabilities.ENERGY_ITEM);
        helper.assertTrue(energy.fillEnergy(100, false) == 0 && energy.forceFillEnergy(100, false) == 0 && energy(stack) == 0,
                "A stack of two batteries took " + energy(stack) + " EU");

        ItemStack single = stack.split(1);
        helper.assertTrue(single.getCapability(IRCapabilities.ENERGY_ITEM).fillEnergy(100, false) == 100 && energy(stack) == 0,
                "A battery split off a stack didn't charge on its own");
        helper.succeed();
    }

    @GameTest(template = TEMPLATE)
    public static void batterySlotsTakeOneBattery(GameTestHelper helper) {
        ItemStack batteries = IRItems.REDSTONE_BATTERY.toStack(64);

        // Pipes and hoppers reach the Battery Box and the Electric Furnace's battery slots
        BlockPos boxPos = new BlockPos(3, 1, 3);
        BlockPos furnacePos = new BlockPos(5, 1, 3);
        helper.setBlock(boxPos, IRMachines.BATTERY_BOX.getBlock());
        helper.setBlock(furnacePos, IRMachines.ELECTRIC_FURNACE.getBlock());
        IItemHandler box = helper.getLevel().getCapability(Capabilities.ItemHandler.BLOCK, helper.absolutePos(boxPos), Direction.UP);
        IItemHandler furnace = helper.getLevel().getCapability(Capabilities.ItemHandler.BLOCK, helper.absolutePos(furnacePos), Direction.UP);
        helper.assertTrue(box != null && furnace != null, "No item handler on the Battery Box or the Electric Furnace");
        for (int slot = 0; slot < 2; slot++) {
            int left = box.insertItem(slot, batteries.copy(), false).getCount();
            helper.assertTrue(left == 63, "Battery Box slot " + slot + " took " + (64 - left) + " batteries");
        }
        int furnaceLeft = furnace.insertItem(2, batteries.copy(), false).getCount();
        helper.assertTrue(furnaceLeft == 63, "The Electric Furnace's battery slot took " + (64 - furnaceLeft) + " batteries");

        // Other machines keep their battery slot from pipes, so their screens' slots limit it
        BlockPos maceratorPos = new BlockPos(7, 1, 3);
        helper.setBlock(maceratorPos, IRMachines.MACERATOR.getBlock());
        MachineBlockEntity macerator = helper.getBlockEntity(maceratorPos);
        ChargingSlot slot = new ChargingSlot(macerator.getItemHandler(), 3, ChargingSlot.ChargeMode.DECHARGE, 0, 0);
        helper.assertTrue(slot.getMaxStackSize(batteries) == 1, "The Macerator's battery slot takes " + slot.getMaxStackSize(batteries) + " batteries");
        helper.succeed();
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void batterySlotsWorkWithoutAScreen(GameTestHelper helper) {
        BlockPos boxPos = new BlockPos(3, 1, 3);
        BlockPos maceratorPos = new BlockPos(7, 1, 3);
        helper.setBlock(boxPos, IRMachines.BATTERY_BOX.getBlock());
        helper.setBlock(maceratorPos, IRMachines.MACERATOR.getBlock());
        MachineBlockEntity box = helper.getBlockEntity(boxPos);
        MachineBlockEntity macerator = helper.getBlockEntity(maceratorPos);
        box.getEuStorage().setEnergyStored(10_000);
        box.getItemHandler().insertItem(0, energyItem(IRItems.REDSTONE_BATTERY, 10_000, false), false);
        box.getItemHandler().insertItem(1, energyItem(IRItems.REDSTONE_BATTERY, 0, false), false);
        macerator.getItemHandler().insertItem(3, energyItem(IRItems.REDSTONE_BATTERY, 10_000, false), false);

        helper.runAfterDelay(10, () -> {
            helper.assertTrue(energy(box.getItemHandler().getStackInSlot(0)) < 10_000, "The Battery Box drained nothing from its minus slot");
            helper.assertTrue(energy(box.getItemHandler().getStackInSlot(1)) > 0, "The Battery Box charged nothing in its plus slot");
            helper.assertTrue(macerator.getEuStorage().getEnergyStored() > 0, "The Macerator took nothing from its battery");
            helper.succeed();
        });
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void openScreensDoNotSpeedUpBatterySlots(GameTestHelper helper) {
        BlockPos boxPos = new BlockPos(3, 1, 3);
        helper.setBlock(boxPos, IRMachines.BATTERY_BOX.getBlock());
        EnergyStorageBlockEntity box = helper.getBlockEntity(boxPos);
        box.getEuStorage().setEnergyStored(10_000);
        box.getItemHandler().insertItem(1, energyItem(IRItems.REDSTONE_BATTERY, 0, false), false);

        Inventory inventory = helper.makeMockPlayer(GameType.SURVIVAL).getInventory();
        for (int i = 0; i < 5; i++) {
            new BatteryBoxMenu(i, inventory, box);
        }
        long start = helper.getLevel().getGameTime();

        helper.runAfterDelay(10, () -> {
            // One pass per tick moves at most the RE battery's 32 EU/t
            long ticks = helper.getLevel().getGameTime() - start + 1;
            int charged = energy(box.getItemHandler().getStackInSlot(1));
            helper.assertTrue(charged > 0 && charged <= 32 * ticks, "With 5 screens opened, the battery got " + charged + " EU in " + ticks + " ticks");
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
