package com.portingdeadmods.indrec.client.screens;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.client.screens.MachineScreen;
import com.portingdeadmods.indrec.client.screens.widgets.BatterySlotWidget;
import com.portingdeadmods.indrec.client.screens.widgets.IREnergyBarWidget;
import com.portingdeadmods.indrec.client.screens.widgets.UpgradePanelWidget;
import com.portingdeadmods.indrec.content.blockentities.MinerBlockEntity;
import com.portingdeadmods.indrec.content.menus.MinerMenu;
import com.portingdeadmods.indrec.handlers.energy.IRGenericEnergyWrapper;
import com.portingdeadmods.indrec.registries.IRBlocks;
import com.portingdeadmods.indrec.registries.IRItems;
import com.portingdeadmods.indrec.registries.IRTranslations;
import com.portingdeadmods.portingdeadlibs.client.screens.widgets.RedstonePanelWidget;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.SlotItemHandler;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

public class MinerScreen extends MachineScreen<MinerMenu> {
    public static final ResourceLocation TEXTURE = IndustrialRecrafted.rl("textures/gui/miner.png");
    // The status line sits right of the tool slots, under the output
    private static final int STATUS_CENTER_X = 113;
    private static final int STATUS_Y = 74;
    // Grays out the example items in the empty tool slots
    private static final int GHOST_OVERLAY = 0xA08B8B8B;

    public MinerScreen(MinerMenu menu, Inventory playerInventory, Component title) {
        super(menu, playerInventory, title);
    }

    @Override
    protected void init() {
        super.init();

        this.imageHeight = 186;
        this.inventoryLabelY = this.imageHeight - 94;
        super.init();
        IREnergyBarWidget energyBarWidget = addRenderableOnly(
                new IREnergyBarWidget(this.leftPos + 11, this.topPos + 17, 12, 48, new IRGenericEnergyWrapper(menu.blockEntity.getEuStorage()), IRTranslations.ENERGY_UNIT.component().getString())
                        .setHasBorder(true)
        );
        addPanelWidget(new RedstonePanelWidget(this.leftPos + this.imageWidth, this.topPos + 2));
        addPanelWidget(new UpgradePanelWidget(this.leftPos + this.imageWidth, this.topPos + 2 + 24 + 2));
        addRenderableOnly(new BatterySlotWidget(this.leftPos + 8, this.topPos + 14 + energyBarWidget.getHeight() + 5));
    }

    @Override
    protected void renderBg(@NotNull GuiGraphics guiGraphics, float partialTick, int mouseX, int mouseY) {
        super.renderBg(guiGraphics, partialTick, mouseX, mouseY);

        // Shows what goes into the empty tool slots
        this.renderGhostItem(guiGraphics, MinerBlockEntity.PIPE_SLOT, MinerMenu.PIPE_SLOT_Y, new ItemStack(IRBlocks.MINING_PIPE.get()));
        this.renderGhostItem(guiGraphics, MinerBlockEntity.DRILL_SLOT, MinerMenu.DRILL_SLOT_Y, new ItemStack(IRItems.BASIC_DRILL.get()));
        this.renderGhostItem(guiGraphics, MinerBlockEntity.SCANNER_SLOT, MinerMenu.SCANNER_SLOT_Y, new ItemStack(IRItems.OD_SCANNER.get()));
    }

    private void renderGhostItem(GuiGraphics guiGraphics, int slot, int slotY, ItemStack ghost) {
        if (!this.menu.blockEntity.getItemHandler().getStackInSlot(slot).isEmpty()) return;

        int x = this.leftPos + MinerMenu.TOOL_SLOT_X;
        int y = this.topPos + slotY;
        guiGraphics.renderFakeItem(ghost, x, y);
        guiGraphics.fill(RenderType.guiGhostRecipeOverlay(), x, y, x + 16, y + 16, GHOST_OVERLAY);
    }

    @Override
    protected void renderTooltip(@NotNull GuiGraphics guiGraphics, int x, int y) {
        super.renderTooltip(guiGraphics, x, y);

        // What the empty tool slots are for
        if (this.menu.getCarried().isEmpty() && this.hoveredSlot instanceof SlotItemHandler slot && !slot.hasItem()
                && slot.getItemHandler() == this.menu.blockEntity.getItemHandler()) {
            Component hint = getSlotHint(slot.getSlotIndex());
            if (hint != null) {
                guiGraphics.renderTooltip(this.font, this.font.split(hint, 160), x, y);
            }
        }
    }

    private static @Nullable Component getSlotHint(int slot) {
        return switch (slot) {
            case MinerBlockEntity.PIPE_SLOT -> IRTranslations.MINER_PIPE_SLOT.component();
            case MinerBlockEntity.DRILL_SLOT -> IRTranslations.MINER_DRILL_SLOT.component();
            case MinerBlockEntity.SCANNER_SLOT -> IRTranslations.MINER_SCANNER_SLOT.component();
            default -> null;
        };
    }

    private Component getStatus() {
        return switch (this.menu.blockEntity.getState()) {
            case IDLE -> IRTranslations.MINER_IDLE.component();
            case WORKING -> IRTranslations.MINER_WORKING.component();
            case RETRACTING -> IRTranslations.MINER_RETRACTING.component();
            case NO_ENERGY -> IRTranslations.MINER_NO_ENERGY.component();
            case NO_PIPES -> IRTranslations.MINER_NO_PIPES.component();
            case OUTPUT_FULL -> IRTranslations.MINER_OUTPUT_FULL.component();
            case BLOCKED -> IRTranslations.MINER_BLOCKED.component();
            case DONE -> IRTranslations.MINER_DONE.component();
        };
    }

    @Override
    protected void renderLabels(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY) {
        super.renderLabels(guiGraphics, mouseX, mouseY);

        Component depth = IRTranslations.MINER_DEPTH.component(this.menu.blockEntity.getDepth());
        guiGraphics.drawString(this.font, depth, this.imageWidth - 8 - this.font.width(depth), this.titleLabelY, 0x404040, false);
        Component status = this.getStatus();
        guiGraphics.drawString(this.font, status, STATUS_CENTER_X - this.font.width(status) / 2, STATUS_Y, 0x404040, false);
    }

    @Override
    public @NotNull ResourceLocation getBackgroundTexture() {
        return TEXTURE;
    }
}
