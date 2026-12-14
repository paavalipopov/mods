package com.portingdeadmods.indrec.content.items.electric;

import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.api.energy.EnergyHandler;
import com.portingdeadmods.indrec.api.energy.EnergyTier;
import com.portingdeadmods.indrec.api.energy.items.SimpleEnergyItem;
import com.portingdeadmods.indrec.registries.IREnergyTiers;
import com.portingdeadmods.indrec.registries.IRTranslations;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.common.Tags;
import org.jetbrains.annotations.NotNull;

import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntSupplier;
import java.util.function.Supplier;

/**
 * IC2's OD (Ore Density) and OV (Ore Value) Scanners. Used by hand, they count the ores in a square of columns
 * below the player, down to the bottom of the world: the OD Scanner gives the total in 5x5, the OV Scanner lists the
 * ores in 9x9. In a Miner they set how far around the shaft it mines ores.
 */
public class ScannerItem extends SimpleEnergyItem {
    private static final int LISTED_ORES = 6;
    private static final int COOLDOWN = 20;

    private final int radius;
    private final IntSupplier energyUsage;
    private final boolean listsOres;

    public ScannerItem(Properties properties, Supplier<? extends EnergyTier> energyTier, IntSupplier energyCapacity, IntSupplier energyUsage, int radius, boolean listsOres) {
        super(properties, energyTier, energyCapacity);
        this.radius = radius;
        this.energyUsage = energyUsage;
        this.listsOres = listsOres;
    }

    public static ScannerItem odScanner(Properties properties) {
        return new ScannerItem(properties, IREnergyTiers.LOW, () -> IRConfig.odScannerCapacity, () -> IRConfig.odScannerEnergyUsage, 2, false);
    }

    public static ScannerItem ovScanner(Properties properties) {
        return new ScannerItem(properties, IREnergyTiers.MEDIUM, () -> IRConfig.ovScannerCapacity, () -> IRConfig.ovScannerEnergyUsage, 4, true);
    }

    /**
     * How far the scanned square reaches from its center: 2 for the OD Scanner's 5x5, 4 for the OV Scanner's 9x9
     */
    public int getRadius() {
        return this.radius;
    }

    public int getAreaSize() {
        return this.radius * 2 + 1;
    }

    public static boolean isOre(BlockState state) {
        return state.is(Tags.Blocks.ORES);
    }

    @Override
    public @NotNull InteractionResultHolder<ItemStack> use(@NotNull Level level, @NotNull Player player, @NotNull InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        int cost = this.energyUsage.getAsInt();
        EnergyHandler energy = this.getEnergyCap(stack);
        boolean creative = player.getAbilities().instabuild;
        if (!creative && (energy == null || energy.getEnergyStored() < cost)) {
            if (!level.isClientSide()) {
                player.displayClientMessage(IRTranslations.SCANNER_NO_ENERGY.component(cost).withStyle(ChatFormatting.RED), true);
            }
            return InteractionResultHolder.fail(stack);
        }

        if (!level.isClientSide()) {
            if (!creative) {
                energy.forceDrainEnergy(cost, false);
            }
            Map<Block, Integer> ores = countOres(level, player.blockPosition(), this.radius);
            int total = ores.values().stream().mapToInt(Integer::intValue).sum();
            player.sendSystemMessage(IRTranslations.SCANNER_ORES.component(this.getAreaSize(), total).withStyle(ChatFormatting.YELLOW));
            if (this.listsOres) {
                ores.entrySet().stream()
                        .sorted(Map.Entry.<Block, Integer>comparingByValue(Comparator.reverseOrder()))
                        .limit(LISTED_ORES)
                        .forEach(entry -> player.sendSystemMessage(IRTranslations.SCANNER_ORE_COUNT.component(entry.getKey().getName(), entry.getValue()).withStyle(ChatFormatting.GRAY)));
            }
            player.getCooldowns().addCooldown(this, COOLDOWN);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }

    /**
     * The ores in the columns within the radius around a position, from below it to the bottom of the world
     */
    public static Map<Block, Integer> countOres(Level level, BlockPos center, int radius) {
        Map<Block, Integer> ores = new HashMap<>();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int dx = -radius; dx <= radius; dx++) {
            for (int dz = -radius; dz <= radius; dz++) {
                pos.set(center.getX() + dx, center.getY(), center.getZ() + dz);
                if (!level.isLoaded(pos)) continue;

                for (int y = center.getY() - 1; y >= level.getMinBuildHeight(); y--) {
                    pos.setY(y);
                    BlockState state = level.getBlockState(pos);
                    if (isOre(state)) {
                        ores.merge(state.getBlock(), 1, Integer::sum);
                    }
                }
            }
        }
        return ores;
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, @NotNull TooltipContext ctx, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        tooltip.add(IRTranslations.SCANNER_TOOLTIP.component(this.getAreaSize()).withStyle(ChatFormatting.GRAY));
        super.appendHoverText(stack, ctx, tooltip, flag);
    }
}
