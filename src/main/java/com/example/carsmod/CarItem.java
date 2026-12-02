package com.example.carsmod;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

public class CarItem extends Item {
    private final int variant;

    public CarItem(int variant, Properties props) {
        super(props);
        this.variant = variant;
    }

    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        Level level = ctx.getLevel();
        if (!(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
        BlockPos pos = ctx.getClickedPos().relative(ctx.getClickedFace());
        CarEntity car = CarsMod.CAR.get().create(server);
        if (car == null) return InteractionResult.FAIL;
        car.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, ctx.getRotation(), 0.0F);
        car.yBodyRot = ctx.getRotation();
        car.yHeadRot = ctx.getRotation();
        car.setVariant(variant);
        server.addFreshEntity(car);
        if (ctx.getPlayer() != null && !ctx.getPlayer().getAbilities().instabuild) {
            ctx.getItemInHand().shrink(1);
        }
        return InteractionResult.CONSUME;
    }
}
