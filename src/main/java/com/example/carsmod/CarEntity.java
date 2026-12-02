package com.example.carsmod;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;

/** A drivable car. W/S = gas/brake, A/D = steer, Shift = get out. */
public class CarEntity extends Mob {
    private static final EntityDataAccessor<Integer> VARIANT =
            SynchedEntityData.defineId(CarEntity.class, EntityDataSerializers.INT);
    private static final double[] MAX_SPEED = {0.85D, 0.95D, 1.05D}; // blocks per tick
    private double speed;

    public CarEntity(EntityType<? extends Mob> type, Level level) {
        super(type, level);
        this.setMaxUpStep(1.0F);
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 60.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.25D);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(VARIANT, 0);
    }

    public int getVariant() { return Mth.clamp(this.entityData.get(VARIANT), 0, 2); }
    public void setVariant(int v) { this.entityData.set(VARIANT, v); }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Variant", getVariant());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setVariant(tag.getInt("Variant"));
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player.isSecondaryUseActive()) return InteractionResult.PASS;
        if (!this.level().isClientSide) player.startRiding(this);
        return InteractionResult.sidedSuccess(this.level().isClientSide);
    }

    @Override
    @Nullable
    public LivingEntity getControllingPassenger() {
        Entity e = this.getFirstPassenger();
        return e instanceof Player p ? p : null;
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) { return this.getPassengers().isEmpty(); }

    @Override
    public double getPassengersRidingOffset() { return 0.2D; }

    @Override
    public boolean causeFallDamage(float dist, float mult, DamageSource src) { return false; }

    @Override
    public boolean removeWhenFarAway(double d) { return false; }

    @Override
    protected void dropAllDeathLoot(DamageSource src) {
        this.spawnAtLocation(new ItemStack(CarsMod.carItem(getVariant())));
    }

    @Override
    public void travel(Vec3 input) {
        LivingEntity driver = this.getControllingPassenger();
        if (!this.isAlive() || driver == null) {
            this.speed = 0.0D;
            super.travel(Vec3.ZERO);
            return;
        }
        double max = MAX_SPEED[getVariant()];
        float throttle = driver.zza;
        float steer = driver.xxa;

        if (throttle > 0) speed = Math.min(max, speed + 0.03D);
        else if (throttle < 0) speed = Math.max(-max * 0.35D, speed - 0.05D);
        else speed *= 0.97D;
        if (Math.abs(speed) < 0.004D) speed = 0.0D;
        if (this.isInWater()) speed *= 0.85D;

        float turn = steer * 4.5F * (float) Math.min(1.0D, Math.abs(speed) * 3.0D) * (speed >= 0 ? 1.0F : -1.0F);
        float yaw = this.getYRot() - turn;
        this.setYRot(yaw);
        this.yRotO = yaw;
        this.yBodyRot = yaw;
        this.yHeadRot = yaw;
        this.setXRot(0.0F);
        driver.setYRot(driver.getYRot() - turn);

        double fx = -Mth.sin(yaw * ((float) Math.PI / 180F));
        double fz = Mth.cos(yaw * ((float) Math.PI / 180F));
        double vy = (this.getDeltaMovement().y - 0.08D) * 0.98D;
        this.setDeltaMovement(fx * speed, vy, fz * speed);
        this.move(MoverType.SELF, this.getDeltaMovement());
        if (this.horizontalCollision) speed *= 0.4D;
    }
}
