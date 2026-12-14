package com.portingdeadmods.indrec.api.client.screens;

import org.jetbrains.annotations.Nullable;
import org.jetbrains.annotations.NotNull;
import com.portingdeadmods.indrec.api.energy.EnergyHandler;
import com.portingdeadmods.indrec.api.energy.EnergyTier;
import com.portingdeadmods.indrec.registries.IRTranslations;
import net.minecraft.client.gui.GuiGraphics;
import com.portingdeadmods.indrec.api.menus.MachineMenu;
import com.portingdeadmods.portingdeadlibs.api.client.screens.PDLAbstractContainerScreen;
import com.portingdeadmods.portingdeadlibs.api.client.screens.widgets.MenuWidgetContext;
import com.portingdeadmods.portingdeadlibs.api.client.screens.widgets.PanelWidget;
import net.minecraft.client.renderer.Rect2i;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

import java.util.ArrayList;
import java.util.List;

public abstract class MachineScreen<T extends MachineMenu<?>> extends PDLAbstractContainerScreen<T> {
    protected final List<PanelWidget> panelWidgets;

    public MachineScreen(T menu, Inventory playerInventory, Component title) {
        super(menu, playerInventory, title);
        this.panelWidgets = new ArrayList<>();
    }

    @Override
    protected void init() {
        // Widgets get created again whenever the screen is resized
        this.panelWidgets.clear();
        super.init();
    }

    @Override
    protected boolean hasClickedOutside(double mouseX, double mouseY, int guiLeft, int guiTop, int mouseButton) {
        for (Rect2i bounds : this.getBounds()) {
            if (bounds.contains((int) mouseX, (int) mouseY)) {
                return false;
            }
        }
        return super.hasClickedOutside(mouseX, mouseY, guiLeft, guiTop, mouseButton);
    }

    public void addPanelWidget(PanelWidget widget) {
        widget.visitWidgets(this::addRenderableWidget);
        this.panelWidgets.add(widget);
        widget.setContext(new MenuWidgetContext(this.menu, this::onWidgetResize));
    }

    private void onWidgetResize(PanelWidget widget) {
        List<PanelWidget> widgetsToResize = this.panelWidgets.stream().filter(widget1 -> widget1.getY() > widget.getY()).toList();
        for (PanelWidget widget1 : widgetsToResize) {
            if (!widget.isOpen()){
                widget1.setY(widget1.getOriginalY());
            } else {
                widget1.setY(widget.getY() + widget.getOpenHeight() + 2);
            }
            widget1.onWidgetResized(widget);
        }
    }

    public List<Rect2i> getBounds() {
        return this.panelWidgets.stream().map(PanelWidget::getBounds).toList();
    }

    @Override
    protected void renderLabels(@NotNull GuiGraphics guiGraphics, int mouseX, int mouseY) {
        super.renderLabels(guiGraphics, mouseX, mouseY);

        // The same line on every machine's screen, just above the inventory
        Component line = this.getEnergyLine();
        if (line != null) {
            int centerX = (this.getEnergyLineLeft() + this.imageWidth - 8) / 2;
            guiGraphics.drawString(this.font, line, centerX - this.font.width(line) / 2, this.getEnergyLineY(), 0x404040, false);
        }
    }

    /**
     * What the energy line says. Machines take energy, so by default it's the most they take per tick and their
     * tier, which follows a Transformer Upgrade; generators and storage override it with what they give out
     */
    protected @Nullable Component getEnergyLine() {
        EnergyHandler storage = this.menu.blockEntity.getEuStorage();
        if (storage == null) return null;
        EnergyTier tier = storage.getEnergyTier();
        return IRTranslations.ENERGY_INPUT.component(tier.maxInput(), tier.getDisplayName());
    }

    protected static Component outputLine(int perTick, EnergyTier tier) {
        return IRTranslations.ENERGY_OUTPUT.component(perTick, tier.getDisplayName());
    }

    /**
     * Where the line's space starts: right of the battery slot under the energy bar on most screens
     */
    protected int getEnergyLineLeft() {
        return 30;
    }

    protected int getEnergyLineY() {
        return this.inventoryLabelY - 9;
    }
}
