package com.example.carsmod;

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
