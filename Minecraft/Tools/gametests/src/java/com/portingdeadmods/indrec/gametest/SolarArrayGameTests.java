package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IRConfig;
import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.content.blockentities.SolarPanelBlockEntity;
import com.portingdeadmods.indrec.registries.IREnergyTiers;
import com.portingdeadmods.indrec.registries.IRMachines;
import com.portingdeadmods.indrec.utils.machines.IRMachine;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import java.util.List;

/**
 * Solar panel and solar array tests in the empty 36x24x36 structure, which has open sky above it. The time of day is
 * shared by every test that runs at once, so day and night tests run in batches of their own.
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class SolarArrayGameTests {
    private static final String TEMPLATE = "pump_test";
    private static final int MEASURED_TICKS = 40;
    // Light and the time of day take a tick or more to settle after a change
    private static final int SETTLE_TICKS = 20;

    private record Tier(IRMachine machine, int production, int capacity, Object energyTier) {
    }

    private static List<Tier> tiers() {
        return List.of(
                new Tier(IRMachines.BASIC_SOLAR_PANEL, IRConfig.basicSolarPanelEnergyProduction, IRConfig.basicSolarPanelEnergyCapacity, IREnergyTiers.LOW.get()),
                new Tier(IRMachines.LV_SOLAR_ARRAY, 8, 32_000, IREnergyTiers.LOW.get()),
                new Tier(IRMachines.MV_SOLAR_ARRAY, 64, 256_000, IREnergyTiers.MEDIUM.get()),
                new Tier(IRMachines.HV_SOLAR_ARRAY, 512, 2_048_000, IREnergyTiers.HIGH.get()));
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200, batch = "solar_day")
    public static void solarArraysMakeTheirRateByDay(GameTestHelper helper) {
        clearNoon(helper);
        List<Tier> tiers = tiers();
        List<SolarPanelBlockEntity> panels = placeRow(helper, tiers);
        int[] before = new int[tiers.size()];

        helper.startSequence()
                .thenIdle(SETTLE_TICKS)
                .thenExecute(() -> {
                    for (int i = 0; i < tiers.size(); i++) {
                        SolarPanelBlockEntity panel = panels.get(i);
                        Tier tier = tiers.get(i);
                        helper.assertTrue(panel.getEuStorage().getEnergyCapacity() == tier.capacity(), tier.machine().name() + " holds " + panel.getEuStorage().getEnergyCapacity() + " EU, expected " + tier.capacity());
                        helper.assertTrue(panel.getEuStorage().getEnergyTier() == tier.energyTier(), tier.machine().name() + " has the wrong energy tier");
                        helper.assertTrue(panel.getGenerationAmount() == tier.production(), tier.machine().name() + " makes " + panel.getGenerationAmount() + " EU/t, expected " + tier.production());
                        before[i] = panel.getEuStorage().getEnergyStored();
                    }
                })
                .thenIdle(MEASURED_TICKS)
                .thenExecute(() -> {
                    for (int i = 0; i < tiers.size(); i++) {
                        int made = panels.get(i).getEuStorage().getEnergyStored() - before[i];
                        int expected = tiers.get(i).production() * MEASURED_TICKS;
                        helper.assertTrue(made == expected, tiers.get(i).machine().name() + " made " + made + " EU in " + MEASURED_TICKS + " ticks, expected " + expected);
                    }
                })
                .thenSucceed();
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200, batch = "solar_night")
    public static void solarArraysRestAtNight(GameTestHelper helper) {
        helper.getLevel().setWeatherParameters(12_000, 0, false, false);
        helper.getLevel().setDayTime(18_000);
        assertNothingMade(helper, placeRow(helper, tiers()), "at night");
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 200, batch = "solar_day")
    public static void solarArraysNeedTheSky(GameTestHelper helper) {
        clearNoon(helper);
        List<SolarPanelBlockEntity> panels = placeRow(helper, tiers());
        for (int i = 0; i < panels.size(); i++) {
            helper.setBlock(rowPos(i).above(), Blocks.STONE);
        }
        assertNothingMade(helper, panels, "under a roof");
    }

    @GameTest(template = TEMPLATE, timeoutTicks = 20)
    public static void solarArraysTakeEightOfTheTierBelow(GameTestHelper helper) {
        assertRecipe(helper, "lv_solar_array", IRMachines.BASIC_SOLAR_PANEL, IRMachines.LOW_TRANSFORMER, IRMachines.LV_SOLAR_ARRAY);
        assertRecipe(helper, "mv_solar_array", IRMachines.LV_SOLAR_ARRAY, IRMachines.MEDIUM_TRANSFORMER, IRMachines.MV_SOLAR_ARRAY);
        assertRecipe(helper, "hv_solar_array", IRMachines.MV_SOLAR_ARRAY, IRMachines.HIGH_TRANSFORMER, IRMachines.HV_SOLAR_ARRAY);
        helper.succeed();
    }

    private static void assertNothingMade(GameTestHelper helper, List<SolarPanelBlockEntity> panels, String when) {
        int[] before = new int[panels.size()];
        helper.startSequence()
                .thenIdle(SETTLE_TICKS)
                .thenExecute(() -> {
                    for (int i = 0; i < panels.size(); i++) before[i] = panels.get(i).getEuStorage().getEnergyStored();
                })
                .thenIdle(MEASURED_TICKS)
                .thenExecute(() -> {
                    for (int i = 0; i < panels.size(); i++) {
                        int made = panels.get(i).getEuStorage().getEnergyStored() - before[i];
                        helper.assertTrue(made == 0, panels.get(i).getMachine().name() + " made " + made + " EU " + when);
                    }
                })
                .thenSucceed();
    }

    private static void clearNoon(GameTestHelper helper) {
        helper.getLevel().setWeatherParameters(12_000, 0, false, false);
        helper.getLevel().setDayTime(6_000);
    }

    private static BlockPos rowPos(int i) {
        // Four blocks apart, so the panels don't pass energy to each other
        return new BlockPos(2 + 4 * i, 1, 2);
    }

    private static List<SolarPanelBlockEntity> placeRow(GameTestHelper helper, List<Tier> tiers) {
        return java.util.stream.IntStream.range(0, tiers.size()).mapToObj(i -> {
            helper.setBlock(rowPos(i).below(), Blocks.STONE);
            helper.setBlock(rowPos(i), tiers.get(i).machine().getBlock());
            return (SolarPanelBlockEntity) helper.getBlockEntity(rowPos(i));
        }).toList();
    }

    private static void assertRecipe(GameTestHelper helper, String name, IRMachine around, IRMachine middle, IRMachine result) {
        ResourceLocation id = IndustrialRecrafted.rl("crafting/" + name);
        Recipe<?> recipe = helper.getLevel().getRecipeManager().byKey(id).orElseThrow(() -> new AssertionError("No recipe " + id)).value();
        ItemStack output = recipe.getResultItem(helper.getLevel().registryAccess());
        helper.assertTrue(output.is(result.getBlockItem()) && output.getCount() == 1, id + " makes " + output);
        List<Ingredient> ingredients = recipe.getIngredients();
        long outer = ingredients.stream().filter(ingredient -> ingredient.test(new ItemStack(around.getBlockItem()))).count();
        long inner = ingredients.stream().filter(ingredient -> ingredient.test(new ItemStack(middle.getBlockItem()))).count();
        helper.assertTrue(ingredients.size() == 9 && outer == 8 && inner == 1, id + " takes " + outer + " of " + around.name() + " and " + inner + " of " + middle.name());
    }
}
