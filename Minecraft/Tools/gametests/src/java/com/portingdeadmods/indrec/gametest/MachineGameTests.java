package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IRCapabilities;
import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.blockentities.MachineBlockEntity;
import com.portingdeadmods.indrec.content.blockentities.MaceratorBlockEntity;
import com.portingdeadmods.indrec.content.blockentities.SolarPanelBlockEntity;
import com.portingdeadmods.indrec.content.menus.MaceratorMenu;
import com.portingdeadmods.indrec.content.menus.SolarPanelMenu;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.material.Fluids;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Processing machines finish recipes, and generators restart once their storage has room again. Shift-clicking puts
 * electric items into battery slots first and never moves items within the player's own inventory
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class MachineGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 300)
    public static void maceratorsFinishRecipes(GameTestHelper helper) {
        BlockPos pos = new BlockPos(3, 1, 3);
        helper.setBlock(pos, IRMachines.MACERATOR.getBlock());
        MachineBlockEntity macerator = helper.getBlockEntity(pos);
        macerator.getEuStorage().setEnergyStored(10_000);
        macerator.getItemHandler().insertItem(0, new ItemStack(Items.IRON_ORE), false);

        helper.succeedWhen(() -> helper.assertFalse(macerator.getItemHandler().getStackInSlot(1).isEmpty(), "The Macerator made nothing from iron ore"));
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 60)
    public static void geothermalGeneratorsRestartWhenDrained(GameTestHelper helper) {
        BlockPos pos = new BlockPos(3, 1, 3);
        helper.setBlock(pos, IRMachines.GEOTHERMAL_GENERATOR.getBlock());
        MachineBlockEntity generator = helper.getBlockEntity(pos);
        generator.getFluidHandler().fill(new FluidStack(Fluids.LAVA, 1_000), IFluidHandler.FluidAction.EXECUTE);
        generator.getEuStorage().setEnergyStored(generator.getEuStorage().getEnergyCapacity());

        helper.runAfterDelay(10, () -> {
            helper.assertTrue(generator.getFluidHandler().getFluidInTank(0).getAmount() == 1_000, "A full generator burnt lava");
            generator.getEuStorage().setEnergyStored(0);
        });
        helper.runAfterDelay(30, () -> {
            helper.assertTrue(generator.getEuStorage().getEnergyStored() > 0 && generator.getFluidHandler().getFluidInTank(0).getAmount() < 1_000,
                    "The drained generator didn't start again");
            helper.succeed();
        });
    }

    @GameTest(template = TEMPLATE)
    public static void shiftClickUsesMachineSlots(GameTestHelper helper) {
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        Inventory inventory = player.getInventory();

        // A battery goes to the Macerator's battery slot, not its input slot, which takes anything
        BlockPos maceratorPos = new BlockPos(3, 1, 3);
        helper.setBlock(maceratorPos, IRMachines.MACERATOR.getBlock());
        MaceratorBlockEntity macerator = helper.getBlockEntity(maceratorPos);
        MaceratorMenu maceratorMenu = new MaceratorMenu(0, inventory, macerator);
        ItemStack battery = IRItems.REDSTONE_BATTERY.toStack();
        battery.getCapability(IRCapabilities.ENERGY_ITEM).setEnergyStored(1_000);
        inventory.setItem(9, battery);
        maceratorMenu.quickMoveStack(player, menuSlot(maceratorMenu, inventory, 9));
        helper.assertTrue(macerator.getItemHandler().getStackInSlot(3).is(IRItems.REDSTONE_BATTERY), "A shift-clicked battery didn't reach the Macerator's battery slot");

        // A Solar Panel has one slot, so the player's own slots right after it are no target
        BlockPos panelPos = new BlockPos(5, 1, 3);
        helper.setBlock(panelPos, IRMachines.BASIC_SOLAR_PANEL.getBlock());
        SolarPanelBlockEntity panel = helper.getBlockEntity(panelPos);
        SolarPanelMenu panelMenu = new SolarPanelMenu(1, inventory, panel);
        inventory.setItem(9, ItemStack.EMPTY);
        inventory.setItem(10, new ItemStack(Items.COBBLESTONE));
        panelMenu.quickMoveStack(player, menuSlot(panelMenu, inventory, 10));
        helper.assertTrue(inventory.getItem(10).is(Items.COBBLESTONE) && inventory.getItem(9).isEmpty(), "Shift-clicking moved cobblestone within the player's inventory");
        helper.succeed();
    }

    private static int menuSlot(AbstractContainerMenu menu, Inventory inventory, int inventorySlot) {
        for (Slot slot : menu.slots) {
            if (slot.container == inventory && slot.getContainerSlot() == inventorySlot) {
                return slot.index;
            }
        }
        throw new IllegalStateException("No slot for inventory slot " + inventorySlot);
    }
}
