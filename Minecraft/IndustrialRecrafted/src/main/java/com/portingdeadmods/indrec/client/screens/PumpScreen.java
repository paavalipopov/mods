package com.portingdeadmods.indrec.client.screens;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.client.screens.MachineScreen;
import com.portingdeadmods.indrec.client.screens.widgets.BatterySlotWidget;
import com.portingdeadmods.indrec.client.screens.widgets.IREnergyBarWidget;
import com.portingdeadmods.indrec.content.blockentities.PumpBlockEntity;
import com.portingdeadmods.indrec.content.menus.PumpMenu;
import com.portingdeadmods.indrec.handlers.energy.IRGenericEnergyWrapper;
import com.portingdeadmods.indrec.registries.IRTranslations;
import com.portingdeadmods.portingdeadlibs.client.screens.widgets.FluidTankWidget;
import com.portingdeadmods.portingdeadlibs.client.screens.widgets.RedstonePanelWidget;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import org.jetbrains.annotations.NotNull;

public class PumpScreen extends MachineScreen<PumpMenu> {
    public static final ResourceLocation TEXTURE = IndustrialRecrafted.rl("textures/gui/pump.png");
    private static final int SIDE_X = 112;
    private static final int SIDE_WIDTH = 58;

    private Button areaButton;
    private FluidTankWidget tank;

    public PumpScreen(PumpMenu menu, Inventory playerInventory, Component title) {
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
        addRenderableOnly(new BatterySlotWidget(this.leftPos + 8, this.topPos + 14 + energyBarWidget.getHeight() + 5));

        this.tank = addRenderableWidget(new FluidTankWidget(this.leftPos + (this.imageWidth - 18) / 2 + 10, this.topPos + 23, FluidTankWidget.TankVariants.SMALL, menu.blockEntity) {
            @Override
            protected void renderWidget(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY, float partialTick) {
                // The widget draws its tooltip as soon as it's drawn, so the button, the labels and the slots drawn
                // after it covered the tooltip. Draw the tank alone here; render() draws the tooltip last.
                boolean hovered = this.isHovered;
                this.isHovered = false;
                super.renderWidget(guiGraphics, mouseX, mouseY, partialTick);
                this.isHovered = hovered;
            }
        });

        this.areaButton = addRenderableWidget(Button.builder(this.getAreaLabel(), button -> this.minecraft.gameMode.handleInventoryButtonClick(this.menu.containerId, PumpMenu.CYCLE_AREA_BUTTON))
                .bounds(this.leftPos + SIDE_X, this.topPos + 20, SIDE_WIDTH, 20)
                .tooltip(Tooltip.create(IRTranslations.PUMP_AREA_TOOLTIP.component()))
                .build());
    }

    @Override
    protected void containerTick() {
        super.containerTick();
        // The area gets synced through the block entity after the server changed it
        this.areaButton.setMessage(this.getAreaLabel());
    }

    private Component getAreaLabel() {
        return switch (this.menu.blockEntity.getArea()) {
            case CHUNK -> IRTranslations.PUMP_AREA_CHUNK.component();
            case CHUNKS_3X3 -> IRTranslations.PUMP_AREA_CHUNKS_3X3.component();
        };
    }

    private Component getStatus() {
        PumpBlockEntity blockEntity = this.menu.blockEntity;
        return switch (blockEntity.getSourceState()) {
            case NONE -> IRTranslations.PUMP_NO_FLUID.component();
            case FINITE -> IRTranslations.PUMP_REMAINING.component(blockEntity.getRemainingSources());
            case ENDLESS -> IRTranslations.PUMP_ENDLESS.component();
            case DRAINED -> IRTranslations.PUMP_DRAINED.component();
        };
    }

    @Override
    protected void renderLabels(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY) {
        super.renderLabels(guiGraphics, mouseX, mouseY);

        Component status = this.getStatus();
        guiGraphics.drawString(this.font, status, SIDE_X + (SIDE_WIDTH - this.font.width(status)) / 2, 48, 0x404040, false);
    }

    @Override
    public void render(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY, float partialTick) {
        super.render(guiGraphics, mouseX, mouseY, partialTick);
        if (this.tank.isHovered()) {
            guiGraphics.renderComponentTooltip(this.font, this.tank.getFluidTooltip(), mouseX, mouseY);
        }
    }

    @Override
    public @NotNull ResourceLocation getBackgroundTexture() {
        return TEXTURE;
    }
}
