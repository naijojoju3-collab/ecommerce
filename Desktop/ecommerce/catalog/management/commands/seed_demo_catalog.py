from decimal import Decimal
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Create demo categories, products, prices, stock, and local product images."

    def build_product_image(self, product_name, image_type):
        image = Image.new("RGB", (900, 700), "#f8fafc")
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()

        draw.rounded_rectangle((30, 30, 870, 670), radius=28, fill="#ffffff", outline="#d8dee9", width=3)
        draw.rectangle((30, 30, 870, 155), fill="#eef2f7")
        draw.text((58, 72), product_name, fill="#111827", font=font)

        if image_type == "mobile":
            draw.rounded_rectangle((330, 200, 570, 590), radius=38, fill="#111827")
            draw.rounded_rectangle((350, 225, 550, 555), radius=24, fill="#dbeafe")
            draw.ellipse((438, 565, 462, 589), fill="#374151")
            draw.ellipse((385, 255, 420, 290), fill="#93c5fd")
            draw.ellipse((430, 255, 465, 290), fill="#60a5fa")
            draw.rectangle((385, 330, 515, 345), fill="#bfdbfe")
            draw.rectangle((385, 365, 485, 380), fill="#bfdbfe")
        elif image_type == "laptop":
            draw.rounded_rectangle((245, 220, 655, 455), radius=16, fill="#111827")
            draw.rectangle((270, 245, 630, 430), fill="#d1fae5")
            draw.polygon([(190, 480), (710, 480), (775, 585), (125, 585)], fill="#9ca3af")
            draw.rectangle((320, 515, 580, 535), fill="#6b7280")
        elif image_type == "rice":
            draw.rounded_rectangle((310, 210, 590, 590), radius=34, fill="#fef3c7", outline="#d97706", width=4)
            draw.rectangle((350, 260, 550, 390), fill="#ffffff")
            draw.text((390, 315), "BASMATI", fill="#92400e", font=font)
            for x in range(355, 545, 28):
                draw.ellipse((x, 430, x + 14, 442), fill="#fde68a")
        elif image_type == "oil":
            draw.rounded_rectangle((360, 220, 540, 590), radius=40, fill="#facc15", outline="#ca8a04", width=4)
            draw.rectangle((392, 165, 508, 230), fill="#f97316")
            draw.rectangle((385, 330, 515, 430), fill="#fff7ed")
            draw.text((425, 372), "OIL", fill="#9a3412", font=font)
        elif image_type == "atta":
            draw.rounded_rectangle((295, 215, 605, 590), radius=30, fill="#fed7aa", outline="#c2410c", width=4)
            draw.rectangle((345, 285, 555, 405), fill="#fff7ed")
            draw.text((410, 338), "ATTA", fill="#9a3412", font=font)
        elif image_type == "milk":
            draw.rounded_rectangle((340, 190, 560, 590), radius=24, fill="#e0f2fe", outline="#0284c7", width=4)
            draw.polygon([(340, 190), (450, 125), (560, 190)], fill="#bae6fd", outline="#0284c7")
            draw.rectangle((385, 335, 515, 430), fill="#ffffff")
            draw.text((425, 374), "MILK", fill="#075985", font=font)
        elif image_type == "sugar":
            draw.rounded_rectangle((315, 230, 585, 585), radius=28, fill="#f3f4f6", outline="#9ca3af", width=4)
            draw.rectangle((360, 300, 540, 390), fill="#ffffff")
            draw.text((405, 338), "SUGAR", fill="#374151", font=font)
        elif image_type == "tea":
            draw.rounded_rectangle((305, 220, 595, 565), radius=28, fill="#bbf7d0", outline="#15803d", width=4)
            draw.rectangle((350, 290, 550, 410), fill="#f0fdf4")
            draw.text((415, 338), "TEA", fill="#166534", font=font)
        elif image_type == "earbuds":
            draw.rounded_rectangle((330, 335, 570, 545), radius=34, fill="#f3f4f6", outline="#9ca3af", width=4)
            draw.ellipse((330, 220, 415, 310), fill="#ffffff", outline="#111827", width=4)
            draw.ellipse((485, 220, 570, 310), fill="#ffffff", outline="#111827", width=4)
            draw.rectangle((373, 300, 395, 410), fill="#111827")
            draw.rectangle((505, 300, 527, 410), fill="#111827")
        elif image_type == "charger":
            draw.rounded_rectangle((330, 245, 570, 560), radius=28, fill="#f9fafb", outline="#6b7280", width=4)
            draw.rectangle((385, 195, 410, 245), fill="#9ca3af")
            draw.rectangle((490, 195, 515, 245), fill="#9ca3af")
            draw.text((405, 390), "30W", fill="#111827", font=font)

        draw.text((58, 625), "Demo product image", fill="#6b7280", font=font)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return ContentFile(buffer.getvalue())

    def attach_image(self, product, image_type):
        filename = f"demo_products/{product.sku.lower()}.png"
        if not default_storage.exists(filename):
            default_storage.save(filename, self.build_product_image(product.name, image_type))
        if product.image.name != filename:
            product.image.name = filename
            product.save(update_fields=["image"])

    def handle(self, *args, **options):
        categories = {
            "Groceries": [
                ("GROC-RICE-5KG", "Premium Basmati Rice 5 kg", "Long-grain basmati rice for everyday meals and biryani.", "799.00", "699.00", 40, "rice"),
                ("GROC-OIL-1L", "Sunflower Cooking Oil 1 L", "Light refined sunflower oil for daily cooking.", "180.00", "159.00", 65, "oil"),
                ("GROC-ATTA-10KG", "Whole Wheat Atta 10 kg", "Fresh chakki-style wheat flour for soft rotis.", "520.00", "489.00", 32, "atta"),
                ("GROC-MILK-1L", "Fresh Toned Milk 1 L", "Pasteurized toned milk for tea, coffee, cereal, and cooking.", "68.00", "62.00", 90, "milk"),
                ("GROC-SUGAR-1KG", "Refined Sugar 1 kg", "Fine quality white sugar for daily kitchen use.", "55.00", "49.00", 85, "sugar"),
                ("GROC-TEA-500G", "Assam Tea 500 g", "Strong Assam tea leaves with rich aroma and color.", "260.00", "229.00", 38, "tea"),
            ],
            "Electronics": [
                ("ELEC-MOB-X1", "Nova X1 Smartphone", "6.5 inch display, 128 GB storage, dual camera, and all-day battery.", "18999.00", "16999.00", 18, "mobile"),
                ("ELEC-MOB-PRO5G", "Galaxy Pro 5G Mobile Phone", "5G smartphone with 8 GB RAM, 256 GB storage, AMOLED display, and 64 MP camera.", "32999.00", "29999.00", 12, "mobile"),
                ("ELEC-LAP-STUDENT", "AeroBook Student Laptop", "14 inch laptop with Intel i5 processor, 8 GB RAM, 512 GB SSD, and Windows 11.", "52999.00", "47999.00", 10, "laptop"),
                ("ELEC-LAP-GAMING", "Striker Gaming Laptop", "15.6 inch gaming laptop with Ryzen 7, 16 GB RAM, RTX graphics, and 1 TB SSD.", "89999.00", "81999.00", 6, "laptop"),
                ("ELEC-EARBUDS-AIR", "AirBeat Wireless Earbuds", "Bluetooth earbuds with noise reduction and fast charging case.", "2499.00", "1999.00", 45, "earbuds"),
                ("ELEC-CHARGER-30W", "30W USB-C Fast Charger", "Compact fast charger compatible with phones and tablets.", "999.00", "749.00", 70, "charger"),
            ],
        }

        created_count = 0
        updated_count = 0

        for category_name, products in categories.items():
            category, _ = Category.objects.get_or_create(name=category_name, defaults={"is_active": True})
            for sku, name, description, price, discount_price, stock, image_type in products:
                product, created = Product.objects.update_or_create(
                    sku=sku,
                    defaults={
                        "category": category,
                        "name": name,
                        "description": description,
                        "price": Decimal(price),
                        "discount_price": Decimal(discount_price),
                        "stock": stock,
                        "is_active": True,
                    },
                )
                self.attach_image(product, image_type)
                created_count += int(created)
                updated_count += int(not created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo catalog ready. Created {created_count} products, updated {updated_count} products with images."
            )
        )
