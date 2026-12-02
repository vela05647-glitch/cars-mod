package com.example.carsmod.client;

import com.example.carsmod.CarEntity;
import com.example.carsmod.CarsMod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

public class CarRenderer extends EntityRenderer<CarEntity> {
    private static final ResourceLocation[] TEX = {
        new ResourceLocation(CarsMod.MODID, "textures/entity/car_blue.png"),
        new ResourceLocation(CarsMod.MODID, "textures/entity/car_white.png"),
        new ResourceLocation(CarsMod.MODID, "textures/entity/car_gray.png")
    };
    private final CarModel[] models = new CarModel[3];

    public CarRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 1.1F;
        for (int i = 0; i < 3; i++) models[i] = new CarModel(ctx.bakeLayer(CarModels.LAYERS[i]));
    }

    @Override
    public void render(CarEntity car, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int light) {
        ps.pushPose();
        float bodyYaw = Mth.rotLerp(pt, car.yRotO, car.getYRot());
        ps.mulPose(Axis.YP.rotationDegrees(180.0F - bodyYaw));
        ps.scale(-1.0F, -1.0F, 1.0F);
        ps.translate(0.0D, -1.501D, 0.0D);
        int v = car.getVariant();
        VertexConsumer vc = buf.getBuffer(models[v].renderType(TEX[v]));
        models[v].renderToBuffer(ps, vc, light, OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
        ps.popPose();
        super.render(car, yaw, pt, ps, buf, light);
    }

    @Override
    public ResourceLocation getTextureLocation(CarEntity car) { return TEX[car.getVariant()]; }
}
