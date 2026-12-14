package com.portingdeadmods.indrec.content.menus;

import com.portingdeadmods.indrec.api.menus.MachineMenu;
import com.portingdeadmods.indrec.content.blockentities.PumpBlockEntity;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.SlotItemHandler;
import org.jetbrains.annotations.NotNull;

public class PumpMenu extends MachineMenu<PumpBlockEntity> {
    public static final int CYCLE_AREA_BUTTON = 0;
    // Buttons 1 to MAX_LISTED_FLUIDS choose the listed fluid with that number
    public static final int SELECT_FLUID_BUTTON = 1;

    public PumpMenu(int containerId, @NotNull Inventory inv, @NotNull PumpBlockEntity blockEntity) {
        super(IRMachines.PUMP.getMenuType(), containerId, inv, blockEntity);
        IItemHandler handler = blockEntity.getItemHandler();
        // Rows 17 to 71, like the fluid buttons and the tank beside them
        this.addSlot(new SlotItemHandler(handler, PumpBlockEntity.INPUT_SLOT, 73, 18));
        this.addSlot(new SlotItemHandler(handler, PumpBlockEntity.OUTPUT_SLOT, 73, 54));
        this.addSlot(new ChargingSlot(handler, PumpBlockEntity.BATTERY_SLOT, ChargingSlot.ChargeMode.DECHARGE, 9, 68));

        addPlayerInventory(inv, 83 + 21);
        addPlayerHotbar(inv, 141 + 21);
    }

    public PumpMenu(int containerId, @NotNull Inventory inv, FriendlyByteBuf byteBuf) {
        this(containerId, inv, (PumpBlockEntity) inv.player.level().getBlockEntity(byteBuf.readBlockPos()));
    }

    // The screen's area button sends this through vanilla's container button packet
    @Override
    public boolean clickMenuButton(@NotNull Player player, int id) {
        if (id == CYCLE_AREA_BUTTON) {
            if (!player.level().isClientSide()) {
                this.blockEntity.cycleArea();
            }
            return true;
        }
        if (id >= SELECT_FLUID_BUTTON && id < SELECT_FLUID_BUTTON + PumpBlockEntity.MAX_LISTED_FLUIDS) {
            if (!player.level().isClientSide()) {
                this.blockEntity.selectListedFluid(id - SELECT_FLUID_BUTTON);
            }
            return true;
        }
        return super.clickMenuButton(player, id);
    }
}
