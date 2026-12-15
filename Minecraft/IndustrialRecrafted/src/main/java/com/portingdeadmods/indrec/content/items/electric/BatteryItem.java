package com.portingdeadmods.indrec.content.items.electric;

import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.api.energy.EnergyHandler;
import com.portingdeadmods.indrec.api.energy.EnergyTier;
import com.portingdeadmods.indrec.api.energy.items.SimpleEnergyItem;
import com.portingdeadmods.indrec.handlers.energy.ComponentEuStorage;
import com.portingdeadmods.indrec.registries.IRDataComponents;
import com.portingdeadmods.indrec.registries.IREnergyTiers;
import com.portingdeadmods.indrec.registries.IRTranslations;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.energy.IEnergyStorage;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntSupplier;
import java.util.function.Supplier;

public class BatteryItem extends SimpleEnergyItem {
    /**
     * Empty batteries stack up to this many. A charged one keeps its own slot: a stack shares one energy component, so
     * it can't hold a charge for each battery
     */
    public static final int EMPTY_STACK_SIZE = 64;

    private final int stages;
    private final boolean barVisible;

    public BatteryItem(Properties properties, Supplier<? extends EnergyTier> energyTier, IntSupplier defaultEnergyCapacity, int stages, boolean barVisible) {
        super(properties, energyTier, defaultEnergyCapacity);
        this.stages = stages;
        this.barVisible = barVisible;
    }

    public static BatteryItem batteryItem(Properties properties) {
        return new BatteryItem(properties, IREnergyTiers.LOW, () -> IRConfig.basicBatteryCapacity, 6, false);
    }

    public static BatteryItem energyCrystalItem(Properties properties) {
        return new BatteryItem(properties, IREnergyTiers.HIGH, () -> IRConfig.energyCrystalCapacity, 2, true);
    }

    public static BatteryItem lapotronCrystalItem(Properties properties) {
        return new BatteryItem(properties, IREnergyTiers.INSANE, () -> IRConfig.lapotronCrystalCapacity, 2, true);
    }

    public int getStages() {
        return stages;
    }

    public float getBatteryStage(ItemStack itemStack) {
        EnergyHandler energyStorage = getEnergyCap(itemStack);
        return ((float) energyStorage.getEnergyStored() / energyStorage.getEnergyCapacity()) * (this.stages - 1);
    }

    @Override
    public boolean isBarVisible(ItemStack p_150899_) {
        return this.barVisible;
    }

    @Override
    public int getMaxStackSize(ItemStack stack) {
        ComponentEuStorage storage = stack.get(IRDataComponents.ENERGY);
        return storage == null || storage.energyStored() <= 0 ? EMPTY_STACK_SIZE : 1;
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        if (level.isClientSide()) return;
        // Older builds saved a switched off battery as false, which kept it from stacking with new ones
        if (Boolean.FALSE.equals(stack.get(IRDataComponents.ACTIVE))) {
            stack.remove(IRDataComponents.ACTIVE);
        }
        if (!(entity instanceof Player player) || !stack.getOrDefault(IRDataComponents.ACTIVE, false)) return;
        if (level.getGameTime() % 3 != 0) return;

        EnergyHandler battery = getEnergyCap(stack);
        for (ItemStack target : chargeTargets(player.getInventory())) {
            if (battery.getEnergyStored() <= 0) return;
            this.charge(battery, target);
        }
    }

    /**
     * What an active battery charges, the items in use first: the held item, the offhand, worn armor, then the rest of
     * the inventory. Batteries are left out, so two active ones don't pass energy back and forth
     */
    private static List<ItemStack> chargeTargets(Inventory inventory) {
        List<ItemStack> targets = new ArrayList<>();
        targets.add(inventory.getSelected());
        targets.addAll(inventory.offhand);
        targets.addAll(inventory.armor);
        for (int i = 0; i < inventory.items.size(); i++) {
            if (i != inventory.selected) {
                targets.add(inventory.items.get(i));
            }
        }
        targets.removeIf(target -> target.isEmpty() || target.getItem() instanceof BatteryItem);
        return targets;
    }

    private void charge(EnergyHandler battery, ItemStack target) {
        int maxOutput = this.getEnergyTier().maxOutput();
        EnergyHandler euStorage = getEnergyCap(target);
        if (euStorage != null) {
            int canAccept = euStorage.fillEnergy(maxOutput, true);
            if (canAccept > 0) {
                euStorage.fillEnergy(battery.drainEnergy(canAccept, false), false);
            }
            return;
        }

        IEnergyStorage feStorage = target.getCapability(Capabilities.EnergyStorage.ITEM);
        if (feStorage != null) {
            int canAccept = feStorage.receiveEnergy(maxOutput, true);
            if (canAccept > 0) {
                feStorage.receiveEnergy(battery.drainEnergy(canAccept, false), false);
            }
        }
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level pLevel, Player pPlayer, InteractionHand pUsedHand) {
        ItemStack itemStack = pPlayer.getItemInHand(pUsedHand);
        if (pPlayer.isShiftKeyDown()) {
            boolean active = !itemStack.getOrDefault(IRDataComponents.ACTIVE, false);
            // Switched off means no component, as on a new battery, so the two stack
            if (active) {
                itemStack.set(IRDataComponents.ACTIVE, true);
            } else {
                itemStack.remove(IRDataComponents.ACTIVE);
            }
            pPlayer.displayClientMessage(chargingStatus(active), true);
            return InteractionResultHolder.success(itemStack);
        }
        return InteractionResultHolder.fail(itemStack);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(chargingStatus(stack.getOrDefault(IRDataComponents.ACTIVE, false)));
        tooltip.add(IRTranslations.BATTERY_CHARGING_HINT.component().withStyle(ChatFormatting.DARK_GRAY));
        super.appendHoverText(stack, ctx, tooltip, flag);
    }

    private static Component chargingStatus(boolean active) {
        Component state = active
                ? IRTranslations.ACTIVE.component().withStyle(ChatFormatting.GREEN)
                : IRTranslations.INACTIVE.component().withStyle(ChatFormatting.RED);
        return IRTranslations.BATTERY_CHARGING.component(state).withStyle(ChatFormatting.GRAY);
    }
}