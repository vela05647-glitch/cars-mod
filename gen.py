import math, os, json, shutil
from PIL import Image, ImageDraw

ROOT = "/home/claude/carsmod"
PKG = "com/example/carsmod"
MODID = "carsmod"
if os.path.exists(ROOT): shutil.rmtree(ROOT)

DARK=(16,18,24); GLASS=(22,28,42); SILVER=(196,202,212); TIRE=(16,16,18); RED=(208,18,28)

def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c)

class Car:
    def __init__(s,name):
        s.name=name; s.boxes=[]
    def box(s,col,x,y,z,w,h,d):
        s.boxes.append(dict(col=col,x=x,y=y,z=z,w=int(w),h=int(h),d=int(d)))
    def sym(s,col,x,y,z,w,h,d):
        s.box(col,x,y,z,w,h,d); s.box(col,-x-w,y,z,w,h,d)
    def layout(s):
        cx=cy=rh=0
        for b in s.boxes:
            fw=2*b['d']+2*b['w']; fh=b['d']+b['h']
            if cx+fw>256: cx=0; cy+=rh; rh=0
            b['u']=cx; b['v']=cy; cx+=fw; rh=max(rh,fh)
        assert cy+rh<=512, (s.name, cy+rh)
    def texture(s):
        img=Image.new("RGBA",(256,512),(0,0,0,0)); dr=ImageDraw.Draw(img)
        for b in s.boxes:
            u,v,w,h,d=b['u'],b['v'],b['w'],b['h'],b['d']; col=b['col']
            def R(x0,y0,x1,y1,c): dr.rectangle([x0,y0,x1-1,y1-1],fill=c+(255,))
            R(u,v+d,u+2*d+2*w,v+d+h,shade(col,0.95))
            R(u+d,v,u+d+w,v+d,shade(col,1.18))
            R(u+d+w,v,u+2*w+d,v+d,shade(col,0.5))
            R(u+d,v+d,u+d+w,v+d+h,shade(col,0.9))
            R(u+2*d+w,v+d,u+2*d+2*w,v+d+h,shade(col,0.85))
        return img
    def java(s,fn):
        out=[]
        out.append("    public static LayerDefinition %s() {"%fn)
        out.append("        MeshDefinition mesh = new MeshDefinition();")
        out.append("        PartDefinition root = mesh.getRoot();")
        out.append("        root.addOrReplaceChild(\"body\", CubeListBuilder.create()")
        for b in s.boxes:
            out.append("            .texOffs(%d, %d).addBox(%.2ff, %.2ff, %.2ff, %d, %d, %d)"%(
                b['u'],b['v'],b['x'],-(b['y']+b['h']),-(b['z']+b['d']),b['w'],b['h'],b['d']))
        out.append("            , PartPose.offset(0.0F, 24.0F, 0.0F));")
        out.append("        return LayerDefinition.create(mesh, 256, 512);")
        out.append("    }")
        return "\n".join(out)

def wheel(c,zc,P):
    c.sym(TIRE,11,0,zc-4,6,12,8)
    c.sym(TIRE,11,2,zc-6,6,8,12)
    c.sym(TIRE,11,1,zc-5,6,10,10)
    c.sym(P['rim'],16.6,3.5,zc-2.5,1,5,5)
    c.sym(P['hub'],17.1,5,zc-1,1,2,2)
    if P.get('caliper'):
        c.sym(P['caliper'],16.5,4,zc+2.6,1,4,2)

def build(name,P):
    c=Car(name); B=P['body']
    chw=P['cab_hw']; cz0=P['cab_z0']; cl=P['cab_len']; ch=P['cab_h']; zf=cz0+cl
    c.box(DARK,-15,2,-33,30,2,66)
    c.box(B,-17,4,-15.5,34,7,31)
    for zc in (22,-22):
        c.box(B,-11,4,zc-6.5,22,6,13)
        c.sym(B,10.5,12.4,zc-8,7,2,16)
        wheel(c,zc,P)
    c.box(B,-16,4,28.5,32,5,8)
    c.box(B,-16,4,-36.5,32,4,8)
    c.box(B,-13,8,12,26,3,12)
    c.box(B,-12,8,24,24,2,12)
    c.box(B,-15,8,-36,30,3,20)
    # cabin
    c.box(B,-chw,11,cz0,2*chw,ch-1,cl-3)
    c.box(P['roof'],-(chw-1),10+ch,cz0+1,2*chw-2,1,cl-5)
    c.sym(GLASS,chw-0.5,11.5,cz0+2,1,ch-2,cl-6)
    c.box(GLASS,-(chw-1),11,zf-3,2*chw-2,3,6)
    c.box(GLASS,-(chw-1),14,zf-5,2*chw-2,ch-3,5)
    c.box(GLASS,-(chw-1),11,cz0-1,2*chw-2,ch-2,2)
    # nose details
    c.box(DARK,-12,5,36,24,3,1)
    c.box(P['splitter'],-16,2,30.5,32,2,8)
    if P.get('corners'): c.sym(P['corners'],12,3,34,4,4,5)
    c.sym(P['head'],11.5,8.6,31,5,2,4)
    # rear
    c.sym(P['tail'],3,8.5,-36.5,10,2,1)
    c.box(DARK,-12,2,-38,24,2,3)
    c.sym(SILVER,3.5,4,-37.5,2,2,2)
    # sides
    c.sym(DARK,16.5,5.5,-10,1,3,9)
    if P.get('trim'): c.sym(P['trim'],16.9,8,-14,1,1,28)
    if P.get('skirt'): c.sym(P['skirt'],16.5,2.5,-15,2,2,30)
    c.sym(P['mirror'],chw+1,13.5,zf-6,5,2,2)
    # wing
    w=P.get('wing')
    if w and w[0]=='duck': c.box(w[1],-14,11.5,-36,28,1,5)
    if w and w[0]=='big':
        col=w[1]
        c.sym(col,8,11,-34,2,5,2)
        c.box(col,-17,16,-37,34,1,6)
        c.sym(col,16.5,14.5,-37,1,4,6)
    if P.get('buttress'):
        c.sym(B,9,11,-34,2,3,18)
    if P.get('stripe'):
        s=P['stripe']
        c.sym(s,1,10.2,12,2,1,12)
        c.sym(s,1,9.2,24,2,1,12)
        c.sym(s,1,10.2+ch,cz0+1,2,1,cl-5)
        c.sym(s,1,10.2,-36,2,1,20)
    c.layout()
    return c

CARS=[
 ("blue", dict(body=(28,62,200),roof=(18,22,34),cab_hw=11,cab_z0=-12,cab_len=18,cab_h=5,
   trim=SILVER,splitter=(20,22,28),head=(225,235,255),tail=RED,mirror=(28,62,200),
   rim=(176,181,192),hub=(70,72,80),wing=('duck',(28,62,200)))),
 ("white", dict(body=(240,240,242),roof=(240,240,242),cab_hw=11,cab_z0=-12,cab_len=18,cab_h=5,
   splitter=RED,corners=RED,skirt=RED,head=(230,235,245),tail=(200,20,20),mirror=RED,
   rim=(52,54,60),hub=(150,150,158),caliper=RED,wing=('big',RED))),
 ("gray", dict(body=(70,74,80),roof=(70,74,80),cab_hw=10,cab_z0=-12,cab_len=18,cab_h=5,
   splitter=(24,24,28),head=(235,240,250),tail=RED,mirror=(20,20,22),
   rim=(52,54,60),hub=(150,150,158),caliper=RED,wing=('big',(36,38,42)),
   stripe=(16,16,18),buttress=True)),
]
cars=[build(n,P) for n,P in CARS]

def W(path,txt):
    p=os.path.join(ROOT,path); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(txt)

# textures
for c in cars:
    p=os.path.join(ROOT,"src/main/resources/assets/%s/textures/entity/car_%s.png"%(MODID,c.name))
    os.makedirs(os.path.dirname(p),exist_ok=True); c.texture().save(p)

# item icons (16x16 side silhouettes)
for (n,P),c in zip(CARS,cars):
    im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
    B=P['body']+(255,)
    d.rectangle([1,8,14,11],fill=B)
    d.polygon([(4,8),(6,5),(10,5),(12,8)],fill=B)
    d.polygon([(6,8),(7,6),(9,6),(10,8)],fill=GLASS+(255,))
    d.rectangle([1,11,14,11],fill=DARK+(255,))
    for x in (4,11):
        d.ellipse([x-2,9,x+2,13],fill=TIRE+(255,)); d.point((x,11),fill=P['rim']+(255,))
    if P.get('stripe'): d.line([(5,5),(10,5)],fill=P['stripe']+(255,))
    if n=='white': d.line([(1,11),(14,11)],fill=RED+(255,))
    p=os.path.join(ROOT,"src/main/resources/assets/%s/textures/item/car_%s.png"%(MODID,n))
    os.makedirs(os.path.dirname(p),exist_ok=True); im.save(p)
    W("src/main/resources/assets/%s/models/item/car_%s.json"%(MODID,n),
      json.dumps({"parent":"item/generated","textures":{"layer0":"%s:item/car_%s"%(MODID,n)}},indent=2))

W("src/main/resources/assets/%s/lang/en_us.json"%MODID,json.dumps({
 "item.carsmod.car_blue":"Blue Concept Supercar","item.carsmod.car_white":"White Supercar",
 "item.carsmod.car_gray":"Gray GT Supercar","entity.carsmod.car":"Supercar"},indent=2,ensure_ascii=False))
W("src/main/resources/assets/%s/lang/ru_ru.json"%MODID,json.dumps({
 "item.carsmod.car_blue":"Синий концепт-суперкар","item.carsmod.car_white":"Белый суперкар",
 "item.carsmod.car_gray":"Серый GT-суперкар","entity.carsmod.car":"Суперкар"},indent=2,ensure_ascii=False))
W("src/main/resources/pack.mcmeta",json.dumps({"pack":{"description":"Supercars resources","pack_format":15}},indent=2))
W("src/main/resources/META-INF/mods.toml",'''modLoader="javafml"
loaderVersion="[47,)"
license="MIT"

[[mods]]
modId="carsmod"
version="1.0.0"
displayName="Supercars"
description=\'\'\'Drivable supercars: blue concept, white sport car, gray GT.\'\'\'

[[dependencies.carsmod]]
modId="forge"
mandatory=true
versionRange="[47,)"
ordering="NONE"
side="BOTH"

[[dependencies.carsmod]]
modId="minecraft"
mandatory=true
versionRange="[1.20.1,1.21)"
ordering="NONE"
side="BOTH"
''')

# gradle
W("settings.gradle","""pluginManagement {
    repositories {
        gradlePluginPortal()
        maven { url = 'https://maven.minecraftforge.net/' }
    }
}
plugins { id 'org.gradle.toolchains.foojay-resolver-convention' version '0.7.0' }
rootProject.name = 'carsmod'
""")
W("gradle.properties","org.gradle.jvmargs=-Xmx3G\norg.gradle.daemon=false\n")
W("build.gradle","""plugins {
    id 'eclipse'
    id 'maven-publish'
    id 'net.minecraftforge.gradle' version '[6.0,6.2)'
}

version = '1.0.0'
group = 'com.example.carsmod'
base { archivesName = 'carsmod' }

java.toolchain.languageVersion = JavaLanguageVersion.of(17)

minecraft {
    mappings channel: 'official', version: '1.20.1'
    runs {
        client {
            workingDirectory project.file('run')
            property 'forge.logging.console.level', 'debug'
            mods { carsmod { source sourceSets.main } }
        }
        server {
            workingDirectory project.file('run')
            property 'forge.logging.console.level', 'debug'
            args '--nogui'
            mods { carsmod { source sourceSets.main } }
        }
    }
}

repositories { }

dependencies {
    minecraft 'net.minecraftforge:forge:1.20.1-47.3.0'
}

tasks.named('jar', Jar).configure {
    manifest.attributes(['Specification-Title': 'carsmod', 'Implementation-Version': project.version])
    finalizedBy 'reobfJar'
}
tasks.withType(JavaCompile).configureEach { options.encoding = 'UTF-8' }
""")

# Java
J="src/main/java/"+PKG+"/"
W(J+"CarsMod.java",'''package com.example.carsmod;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

@Mod(CarsMod.MODID)
public class CarsMod {
    public static final String MODID = "carsmod";

    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, MODID);
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, MODID);

    public static final RegistryObject<EntityType<CarEntity>> CAR = ENTITIES.register("car",
            () -> EntityType.Builder.<CarEntity>of(CarEntity::new, MobCategory.MISC)
                    .sized(2.3F, 1.1F).clientTrackingRange(10).build("car"));

    public static final RegistryObject<Item> CAR_BLUE =
            ITEMS.register("car_blue", () -> new CarItem(0, new Item.Properties().stacksTo(1)));
    public static final RegistryObject<Item> CAR_WHITE =
            ITEMS.register("car_white", () -> new CarItem(1, new Item.Properties().stacksTo(1)));
    public static final RegistryObject<Item> CAR_GRAY =
            ITEMS.register("car_gray", () -> new CarItem(2, new Item.Properties().stacksTo(1)));

    public static Item carItem(int variant) {
        return switch (variant) {
            case 1 -> CAR_WHITE.get();
            case 2 -> CAR_GRAY.get();
            default -> CAR_BLUE.get();
        };
    }

    public CarsMod() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ENTITIES.register(bus);
        ITEMS.register(bus);
        bus.addListener(this::onAttributes);
        bus.addListener(this::onCreativeTab);
    }

    private void onAttributes(EntityAttributeCreationEvent e) {
        e.put(CAR.get(), CarEntity.createAttributes().build());
    }

    private void onCreativeTab(BuildCreativeModeTabContentsEvent e) {
        if (e.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
            e.accept(CAR_BLUE);
            e.accept(CAR_WHITE);
            e.accept(CAR_GRAY);
        }
    }
}
''')
W(J+"CarItem.java",'''package com.example.carsmod;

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
''')
W(J+"CarEntity.java",'''package com.example.carsmod;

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
''')
J2="src/main/java/"+PKG+"/client/"
W(J2+"CarModel.java",'''package com.example.carsmod.client;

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
''')
W(J2+"CarModels.java",'''package com.example.carsmod.client;

import com.example.carsmod.CarsMod;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;

/** GENERATED by gen.py - box models of the three cars. */
public class CarModels {
    public static final ModelLayerLocation[] LAYERS = {
        new ModelLayerLocation(new ResourceLocation(CarsMod.MODID, "car_blue"), "main"),
        new ModelLayerLocation(new ResourceLocation(CarsMod.MODID, "car_white"), "main"),
        new ModelLayerLocation(new ResourceLocation(CarsMod.MODID, "car_gray"), "main")
    };

''' + "\n\n".join(c.java(n) for c,n in zip(cars,["blue","white","gray"])) + "\n}\n")
W(J2+"CarRenderer.java",'''package com.example.carsmod.client;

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
''')
W(J2+"ClientEvents.java",'''package com.example.carsmod.client;

import com.example.carsmod.CarsMod;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = CarsMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientEvents {
    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions e) {
        e.registerLayerDefinition(CarModels.LAYERS[0], CarModels::blue);
        e.registerLayerDefinition(CarModels.LAYERS[1], CarModels::white);
        e.registerLayerDefinition(CarModels.LAYERS[2], CarModels::gray);
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
        e.registerEntityRenderer(CarsMod.CAR.get(), CarRenderer::new);
    }
}
''')

# preview
def preview():
    S=6; cv=Image.new('RGB',(3*100*S//1,  (30+ 90)*S),(235,238,242)) 
    cv=Image.new('RGB',(3*84*S,(26+44)*S+10),(235,238,242)); d=ImageDraw.Draw(cv)
    for i,c in enumerate(cars):
        ox=i*84*S+42*S
        for b in sorted(c.boxes,key=lambda b:b['x']+b['w']):
            x0=ox+(b['z'])*S; x1=ox+(b['z']+b['d'])*S
            y1=24*S-b['y']*S; y0=24*S-(b['y']+b['h'])*S
            d.rectangle([x0,y0,x1,y1],fill=b['col'])
        for b in sorted(c.boxes,key=lambda b:b['y']+b['h']):
            x0=ox+b['x']*S; x1=ox+(b['x']+b['w'])*S
            z0=(26*S+10)+ (36-(b['z']+b['d']))*S*0.6; z1=(26*S+10)+(36-b['z'])*S*0.6
            d.rectangle([x0,z0,x1,z1],fill=b['col'])
    cv.save("/home/claude/gen/preview.png")
preview()
print([ (c.name,len(c.boxes)) for c in cars])
