package com.portingdeadmods.indrec.content.menus;

import com.portingdeadmods.indrec.api.menus.MachineMenu;
import com.portingdeadmods.indrec.content.blockentities.MinerBlockEntity;
import com.portingdeadmods.indrec.registries.IRMachines;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.SlotItemHandler;
import org.jetbrains.annotations.NotNull;

public class MinerMenu extends MachineMenu<MinerBlockEntity> {
    public static final int TOOL_SLOT_X = 36;
    public static final int PIPE_SLOT_Y = 18;
    public static final int DRILL_SLOT_Y = 40;
    public static final int SCANNER_SLOT_Y = 62;
    public static final int OUTPUT_X = 108;
    public static final int OUTPUT_Y = 18;

    public MinerMenu(int containerId, @NotNull Inventory inv, @NotNull MinerBlockEntity blockEntity) {
        super(IRMachines.MINER.getMenuType(), containerId, inv, blockEntity);
        IItemHandler handler = blockEntity.getItemHandler();
        this.addSlot(new SlotItemHandler(handler, MinerBlockEntity.PIPE_SLOT, TOOL_SLOT_X, PIPE_SLOT_Y));
        this.addSlot(new SlotItemHandler(handler, MinerBlockEntity.DRILL_SLOT, TOOL_SLOT_X, DRILL_SLOT_Y));
        this.addSlot(new SlotItemHandler(handler, MinerBlockEntity.SCANNER_SLOT, TOOL_SLOT_X, SCANNER_SLOT_Y));
        this.addSlot(new ChargingSlot(handler, MinerBlockEntity.BATTERY_SLOT, ChargingSlot.ChargeMode.DECHARGE, 9, 68));
        for (int row = 0; row < 3; row++) {
            for (int column = 0; column < 3; column++) {
                this.addSlot(new SlotItemHandler(handler, MinerBlockEntity.FIRST_OUTPUT_SLOT + row * 3 + column, OUTPUT_X + column * 18, OUTPUT_Y + row * 18));
            }
        }

        addPlayerInventory(inv, 83 + 21);
        addPlayerHotbar(inv, 141 + 21);
    }

    public MinerMenu(int containerId, @NotNull Inventory inv, FriendlyByteBuf byteBuf) {
        this(containerId, inv, (MinerBlockEntity) inv.player.level().getBlockEntity(byteBuf.readBlockPos()));
    }

    @Override
    protected int getMergeableSlotCount() {
        // Upgrade slots come first, then the Miner's own slots
        return MinerBlockEntity.FIRST_OUTPUT_SLOT + MinerBlockEntity.OUTPUT_SLOTS + this.getUpgradeSlots().size();
    }
}
