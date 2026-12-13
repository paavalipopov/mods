package com.portingdeadmods.indrec.gametest;

import com.portingdeadmods.indrec.IndustrialRecrafted;
import com.portingdeadmods.indrec.registries.IRItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Industrial Recrafted's wrench on Pipez pipes. Pipez isn't a dependency, so it's reached by name, and the test
 * passes without doing anything when Pipez isn't loaded (gametests.gradle loads it with -PpipezJar=<jar>).
 */
@GameTestHolder(IndustrialRecrafted.MODID)
@PrefixGameTestTemplate(false)
public final class PipezWrenchGameTests {
    private static final String TEMPLATE = "pump_test";

    @GameTest(template = TEMPLATE, timeoutTicks = 40)
    public static void wrenchSwitchesPipezExtraction(GameTestHelper helper) {
        if (!ModList.get().isLoaded("pipez")) {
            IndustrialRecrafted.LOGGER.warn("Pipez isn't loaded, so wrenchSwitchesPipezExtraction checked nothing");
            helper.succeed();
            return;
        }
        BlockPos pipe = new BlockPos(3, 1, 3);
        Block itemPipe = BuiltInRegistries.BLOCK.get(ResourceLocation.fromNamespaceAndPath("pipez", "item_pipe"));
        helper.setBlock(pipe, itemPipe);
        // Placed after the pipe, so the pipe reaches out to it
        helper.setBlock(pipe.east(), Blocks.CHEST);

        ServerLevel level = helper.getLevel();
        BlockPos absolute = helper.absolutePos(pipe);
        FakePlayer player = FakePlayerFactory.getMinecraft(level);
        ItemStack wrench = new ItemStack(IRItems.WRENCH.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, wrench);
        player.setShiftKeyDown(true);
        // A point on the pipe's arm towards the chest
        BlockHitResult hit = new BlockHitResult(Vec3.atLowerCornerOf(absolute).add(15 / 16.0, 0.5, 0.5), Direction.UP, absolute, false);

        helper.runAfterDelay(2, () -> {
            helper.assertTrue(connected(level.getBlockState(absolute), "east"), "The pipe didn't connect to the chest");
            helper.assertFalse(isExtracting(level, absolute, Direction.EAST), "The pipe extracts before any wrench click");

            player.gameMode.useItemOn(player, level, wrench, InteractionHand.MAIN_HAND, hit);
            helper.assertTrue(isExtracting(level, absolute, Direction.EAST), "A sneaking click with the wrench didn't make the pipe extract from the chest");

            player.gameMode.useItemOn(player, level, wrench, InteractionHand.MAIN_HAND, hit);
            helper.assertFalse(isExtracting(level, absolute, Direction.EAST), "A second click didn't stop the extraction");

            helper.assertTrue(level.getBlockState(absolute).is(itemPipe), "The wrench removed the pipe");
            helper.assertTrue(wrench.getDamageValue() == 0, "The wrench lost durability on a pipe");
            helper.succeed();
        });
    }

    private static boolean connected(BlockState state, String side) {
        for (Property<?> property : state.getProperties()) {
            if (property.getName().equals(side)) {
                return Boolean.TRUE.equals(state.getValue(property));
            }
        }
        return false;
    }

    private static boolean isExtracting(LevelAccessor level, BlockPos pos, Direction side) {
        Block block = level.getBlockState(pos).getBlock();
        try {
            return (boolean) block.getClass().getMethod("isExtracting", LevelAccessor.class, BlockPos.class, Direction.class)
                    .invoke(block, level, pos, side);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("Pipez's PipeBlock.isExtracting isn't reachable", e);
        }
    }
}
