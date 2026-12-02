package com.example.carsmod.client;

import com.example.carsmod.CarEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.world.entity.Entity;

public class CarModel extends EntityModel<CarEntity> {
    private final ModelPart root;

    public CarModel(ModelPart root) { this.root = root; }

    @Override
    public void setupAnim(CarEntity e, float a, float b, float c, float d, float f) { }

    @Override
    public void renderToBuffer(PoseStack ps, VertexConsumer vc, int light, int overlay,
                               float r, float g, float b, float a) {
        root.render(ps, vc, light, overlay, r, g, b, a);
    }
}
