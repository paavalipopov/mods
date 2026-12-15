package com.portingdeadmods.indrec.content.menus;

import com.portingdeadmods.indrec.api.menus.IRSlotItemHandler;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.SlotItemHandler;

public class ChargingSlot extends IRSlotItemHandler {
    private final ChargeMode mode;

    public ChargingSlot(IItemHandler itemHandler, int index, ChargeMode mode, int xPosition, int yPosition) {
        super(itemHandler, index, xPosition, yPosition);
        this.mode = mode;
    }

    public ChargeMode getMode() {
        return mode;
    }

    // One item at a time: a stack of empty batteries can be neither charged nor drained
    @Override
    public int getMaxStackSize() {
        return 1;
    }

    @Override
    public int getMaxStackSize(ItemStack stack) {
        return Math.min(1, super.getMaxStackSize(stack));
    }

    public enum ChargeMode {
        CHARGE,
        DECHARGE,
    }
}