package com.portingdeadmods.indrec.client.screens;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.api.client.screens.MachineScreen;
import com.portingdeadmods.indrec.client.screens.widgets.BatterySlotWidget;
import com.portingdeadmods.indrec.client.screens.widgets.IREnergyBarWidget;
import com.portingdeadmods.indrec.client.screens.widgets.UpgradePanelWidget;
import com.portingdeadmods.indrec.content.blockentities.PumpBlockEntity;
import com.portingdeadmods.indrec.content.menus.PumpMenu;
import com.portingdeadmods.indrec.handlers.energy.IRGenericEnergyWrapper;
import com.portingdeadmods.indrec.registries.IRTranslations;
import com.portingdeadmods.portingdeadlibs.client.screens.widgets.FluidTankWidget;
import com.portingdeadmods.portingdeadlibs.client.screens.widgets.RedstonePanelWidget;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

public class PumpScreen extends MachineScreen<PumpMenu> {
    public static final ResourceLocation TEXTURE = IndustrialRecrafted.rl("textures/gui/pump.png");
    private static final int SIDE_X = 112;
    private static final int SIDE_WIDTH = 58;
    // The fluid buttons stand in a column between the energy bar and the slots
    private static final int FLUID_BUTTON_X = 29;
    private static final int FLUID_BUTTON_Y = 19;
    private static final int FLUID_BUTTON_WIDTH = 36;
    private static final int FLUID_BUTTON_HEIGHT = 18;
    private static final int FLUID_BUTTON_SPACING = 22;
    private static final int SELECTED_FRAME_COLOR = 0xFFFFD84A;

    private Button areaButton;
    private FluidTankWidget tank;
    private final List<FluidButton> fluidButtons = new ArrayList<>();
    // What the fluid buttons show, to rebuild them when the column changes
    private @Nullable List<PumpBlockEntity.ColumnFluid> shownFluids;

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
        addPanelWidget(new UpgradePanelWidget(this.leftPos + this.imageWidth, this.topPos + 2 + 24 + 2));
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

        this.fluidButtons.clear();
        this.shownFluids = null;
        this.updateFluidButtons();
    }

    /**
     * One button per fluid in the column below, nearest first. The server's list arrives with the block entity
     */
    private void updateFluidButtons() {
        List<PumpBlockEntity.ColumnFluid> fluids = this.menu.blockEntity.getColumnFluids();
        if (!fluids.equals(this.shownFluids)) {
            this.fluidButtons.forEach(this::removeWidget);
            this.fluidButtons.clear();
            for (int i = 0; i < fluids.size(); i++) {
                this.fluidButtons.add(this.addRenderableWidget(new FluidButton(
                        this.leftPos + FLUID_BUTTON_X, this.topPos + FLUID_BUTTON_Y + i * FLUID_BUTTON_SPACING, i, fluids.get(i))));
            }
            this.shownFluids = fluids;
        }
        for (FluidButton button : this.fluidButtons) {
            button.updateTooltip();
        }
    }

    @Override
    protected void containerTick() {
        super.containerTick();
        // The area, the column's fluids and the choice get synced through the block entity after the server changed them
        this.areaButton.setMessage(this.getAreaLabel());
        this.updateFluidButtons();
    }

    private Component getAreaLabel() {
        return switch (this.menu.blockEntity.getArea()) {
            case CHUNK -> IRTranslations.PUMP_AREA_CHUNK.component();
            case CHUNKS_3X3 -> IRTranslations.PUMP_AREA_CHUNKS_3X3.component();
        };
    }

    private Component getStatus() {
        PumpBlockEntity blockEntity = this.menu.blockEntity;
        List<PumpBlockEntity.ColumnFluid> fluids = blockEntity.getColumnFluids();
        if (fluids.isEmpty()) {
            return IRTranslations.PUMP_NO_FLUID.component();
        }
        Fluid selected = blockEntity.getSelectedFluid();
        if (fluids.stream().noneMatch(entry -> entry.fluid() == selected)) {
            // The chosen fluid is gone from the column, but others are there
            return IRTranslations.PUMP_PICK_FLUID.component();
        }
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

    /**
     * Shows a fluid found below the pump, with its texture and depth, and chooses it when clicked.
     * The fluid the pump is set to has a frame
     */
    private final class FluidButton extends AbstractButton {
        private final int index;
        private final PumpBlockEntity.ColumnFluid entry;

        private FluidButton(int x, int y, int index, PumpBlockEntity.ColumnFluid entry) {
            super(x, y, FLUID_BUTTON_WIDTH, FLUID_BUTTON_HEIGHT, entry.fluid().getFluidType().getDescription());
            this.index = index;
            this.entry = entry;
        }

        private boolean isChosen() {
            return PumpScreen.this.menu.blockEntity.getSelectedFluid() == this.entry.fluid();
        }

        private void updateTooltip() {
            Component description = IRTranslations.PUMP_FLUID_DEPTH.component(this.entry.fluid().getFluidType().getDescription(), this.entry.depth());
            Component action = this.isChosen() ? IRTranslations.PUMP_FLUID_PUMPING.component() : IRTranslations.PUMP_FLUID_CHOOSE.component();
            this.setTooltip(Tooltip.create(Component.empty().append(description).append("\n").append(action)));
        }

        @Override
        public void onPress() {
            PumpScreen.this.minecraft.gameMode.handleInventoryButtonClick(PumpScreen.this.menu.containerId, PumpMenu.SELECT_FLUID_BUTTON + this.index);
        }

        @Override
        protected void renderWidget(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY, float partialTick) {
            // The button's background; the name is only in the tooltip, there's no room for it
            Component name = this.getMessage();
            this.setMessage(Component.empty());
            super.renderWidget(guiGraphics, mouseX, mouseY, partialTick);
            this.setMessage(name);

            IClientFluidTypeExtensions fluidExtensions = IClientFluidTypeExtensions.of(this.entry.fluid());
            TextureAtlasSprite sprite = PumpScreen.this.minecraft.getTextureAtlas(InventoryMenu.BLOCK_ATLAS).apply(fluidExtensions.getStillTexture());
            int tint = fluidExtensions.getTintColor();
            guiGraphics.blit(this.getX() + 3, this.getY() + 3, 0, 12, 12, sprite,
                    (tint >> 16 & 0xFF) / 255F, (tint >> 8 & 0xFF) / 255F, (tint & 0xFF) / 255F, 1F);

            String depth = String.valueOf(this.entry.depth());
            int textX = Math.max(this.getX() + 16, this.getX() + this.getWidth() - 3 - PumpScreen.this.font.width(depth));
            guiGraphics.drawString(PumpScreen.this.font, depth, textX, this.getY() + 5, 0xFFFFFF, true);

            if (this.isChosen()) {
                guiGraphics.renderOutline(this.getX(), this.getY(), this.getWidth(), this.getHeight(), SELECTED_FRAME_COLOR);
            }
        }

        @Override
        protected void updateWidgetNarration(@NotNull NarrationElementOutput narrationElementOutput) {
            this.defaultButtonNarrationText(narrationElementOutput);
        }
    }
}
