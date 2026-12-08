import os

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.files import File
from django.core.management.base import BaseCommand

from accounts.models import Profile
from catalogue.models import Category, Item

GROUP_NAMES = ["Administrators", "ReadFast Plus", "Users"]

# (top-level category, its sub-categories)
CATEGORY_TREE = [
    ("Fiction", ["Fantasy", "Thriller", "Romance", "Classics"]),
    ("Non-fiction", ["Self-help", "Biography", "Science"]),
    ("Accessories", ["Bookmarks", "Book lights", "Tote bags"]),
    ("Gifts", ["Gift cards", "Bundles"]),
    ("Early releases", ["Coming soon"]),
]

# Data for products
ITEMS = [
    # ---------- Fiction > Fantasy ----------
    {
        "title": "A Court of Thorns and Roses",
        "author": "Sarah J. Maas",
        "description": "A huntress is taken to a dangerous faerie land and discovers a world far darker than the legends.",
        "price": "12.99",
        "product_format": "paperback",
        "page_count": 432,
        "stock": 124,
        "category": "Fantasy",
        "cover": "acotar-1.jpg",
    },
    {
        "title": "A Court of Mist and Fury",
        "author": "Sarah J. Maas",
        "description": "The second ACOTAR book follows Feyre as she rebuilds her life and learns who she has become.",
        "price": "13.99",
        "product_format": "paperback",
        "page_count": 640,
        "stock": 98,
        "category": "Fantasy",
        "cover": "acotar-2.jpg",
    },
    {
        "title": "A Court of Wings and Ruin",
        "author": "Sarah J. Maas",
        "description": "War is coming to Prythian, and Feyre must decide where her loyalties truly lie.",
        "price": "13.99",
        "product_format": "paperback",
        "page_count": 720,
        "stock": 110,
        "category": "Fantasy",
        "cover": "acotar-3.jpg",
    },
    {
        "title": "A Court of Frost and Starlight",
        "author": "Sarah J. Maas",
        "description": "A shorter, cosier story set during the Winter Solstice after the events of the war.",
        "price": "10.99",
        "product_format": "hardcover",
        "page_count": 272,
        "stock": 150,
        "category": "Fantasy",
        "cover": "acotar-4.jpg",
    },
    {
        "title": "A Court of Silver Flames",
        "author": "Sarah J. Maas",
        "description": "Nesta Archeron takes centre stage in this story of healing, training and a reluctant partnership.",
        "price": "14.99",
        "product_format": "paperback",
        "page_count": 768,
        "stock": 103,
        "category": "Fantasy",
        "cover": "acotar-5.jpg",
    },
    {
        "title": "The Hunger Games",
        "author": "Suzanne Collins",
        "description": "Katniss Everdeen volunteers to take her sister's place in a televised fight for survival.",
        "price": "10.99",
        "product_format": "paperback",
        "page_count": 384,
        "stock": 89,
        "category": "Fantasy",
        "cover": "hunger-games-1.jpg",
    },
    {
        "title": "Catching Fire",
        "author": "Suzanne Collins",
        "description": "After the Games, Katniss finds that surviving was only the beginning.",
        "price": "8.99",
        "product_format": "ebook",
        "page_count": 400,
        "stock": 91,
        "category": "Fantasy",
        "cover": "hunger-games-2.jpg",
    },
    {
        "title": "Mockingjay",
        "author": "Suzanne Collins",
        "description": "The final book of the trilogy, as rebellion spreads across Panem.",
        "price": "10.99",
        "product_format": "paperback",
        "page_count": 400,
        "stock": 72,
        "category": "Fantasy",
        "cover": "hunger-games-3.jpg",
    },
    {
        "title": "Fourth Wing",
        "author": "Rebecca Yarros",
        "description": "Violet Sorrengail enters a war college for dragon riders, where the only way out is to graduate or die.",
        "price": "22.99",
        "product_format": "hardcover",
        "page_count": 528,
        "stock": 25,
        "category": "Fantasy",
        "cover": "fourth-wing-1.jpg",
    },
    {
        "title": "Iron Flame",
        "author": "Rebecca Yarros",
        "description": "Violet's second year at Basgiath brings new dangers and secrets the leaders want buried.",
        "price": "22.99",
        "product_format": "hardcover",
        "page_count": 640,
        "stock": 20,
        "category": "Fantasy",
        "cover": "fourth-wing-2.jpg",
    },
    {
        "title": "Onyx Storm",
        "author": "Rebecca Yarros",
        "description": "The third Empyrean book takes Violet beyond the borders of Navarre in search of allies.",
        "price": "14.99",
        "product_format": "ebook",
        "page_count": 544,
        "stock": 30,
        "category": "Fantasy",
        "cover": "fourth-wing-3.jpg",
    },

    # ---------- Fiction > Romance ----------
    {
        "title": "Red, White & Royal Blue",
        "author": "Casey McQuiston",
        "description": "The First Son of the United States and a British prince go from rivals to something much more.",
        "price": "11.99",
        "product_format": "paperback",
        "page_count": 432,
        "stock": 25,
        "category": "Romance",
        "cover": "red-white-royal-blue.jpg",
    },
    {
        "title": "Things We Never Got Over",
        "author": "Lucy Score",
        "description": "A runaway bride lands in a small town and clashes with its grumpy barber in the first Knockemout book.",
        "price": "13.99",
        "product_format": "paperback",
        "page_count": 580,
        "stock": 20,
        "category": "Romance",
        "cover": "knockemout-1.jpg",
    },
    {
        "title": "Things We Hide from the Light",
        "author": "Lucy Score",
        "description": "The second Knockemout book follows the town's police chief and his new neighbour.",
        "price": "9.99",
        "product_format": "ebook",
        "page_count": 600,
        "stock": 30,
        "category": "Romance",
        "cover": "knockemout-2.jpg",
    },
    {
        "title": "Things We Left Behind",
        "author": "Lucy Score",
        "description": "The Knockemout trilogy ends with a second chance at a love that never quite went away.",
        "price": "13.99",
        "product_format": "paperback",
        "page_count": 620,
        "stock": 20,
        "category": "Romance",
        "cover": "knockemout-3.jpg",
    },
    {
        "title": "Aristotle and Dante Discover the Secrets of the Universe",
        "author": "Benjamin Alire Sáenz",
        "description": "Two teenage boys meet one summer in El Paso and build a friendship that changes both their lives.",
        "price": "10.99",
        "product_format": "paperback",
        "page_count": 368,
        "stock": 20,
        "category": "Romance",
        "cover": "aristotle-and-dante.jpg",
    },

    # ---------- Fiction > Thriller ----------
    {
        "title": "The Housemaid",
        "author": "Freida McFadden",
        "description": "A woman with a past takes a live-in job with a wealthy family, but the house hides more than she does.",
        "price": "10.99",
        "product_format": "paperback",
        "page_count": 336,
        "stock": 30,
        "category": "Thriller",
        "cover": "the-housemaid.jpg",
    },
    {
        "title": "Ward D",
        "author": "Freida McFadden",
        "description": "A medical student spends one night on a locked psychiatric ward, and not everyone will make it to morning.",
        "price": "11.99",
        "product_format": "paperback",
        "page_count": 320,
        "stock": 25,
        "category": "Thriller",
        "cover": "ward-d.jpg",
    },
    {
        "title": "Trad Wife",
        "author": "Saratoga Schaefer",
        "description": "A would-be influencer chases the perfect traditional life online, and pays a terrible price for it.",
        "price": "19.99",
        "product_format": "hardcover",
        "page_count": 304,
        "stock": 15,
        "category": "Thriller",
        "cover": "trad-wife.jpg",
    },
    {
        "title": "Under the Dome",
        "author": "Stephen King",
        "description": "A small Maine town is suddenly sealed off from the world by an invisible barrier.",
        "price": "16.99",
        "product_format": "paperback",
        "page_count": 1088,
        "stock": 10,
        "category": "Thriller",
        "cover": "under-the-dome.jpg",
    },

    # ---------- Fiction > Classics ----------
    {
        "title": "Pride and Prejudice",
        "author": "Jane Austen",
        "description": "Elizabeth Bennet and Mr Darcy misjudge each other in Austen's best-loved novel.",
        "price": "6.99",
        "product_format": "paperback",
        "page_count": 432,
        "stock": 40,
        "category": "Classics",
        "cover": "pride-and-prejudice.jpg",
    },
    {
        "title": "Jane Eyre",
        "author": "Charlotte Brontë",
        "description": "An orphaned governess finds independence, and a mystery, at Thornfield Hall.",
        "price": "3.99",
        "product_format": "ebook",
        "page_count": 532,
        "stock": 58,
        "category": "Classics",
        "cover": "jane-eyre.jpg",
    },

    # ---------- Non-fiction ----------
    {
        "title": "Atomic Habits",
        "author": "James Clear",
        "description": "Small changes, remarkable results: a practical guide to building good habits.",
        "price": "16.50",
        "product_format": "hardcover",
        "page_count": 320,
        "stock": 15,
        "category": "Self-help",
        "cover": "atomic-habits.jpg",
    },
    {
        "title": "Educated",
        "author": "Tara Westover",
        "description": "A memoir of growing up without school in rural Idaho and going on to earn a PhD.",
        "price": "18.99",
        "product_format": "audiobook",
        # Audiobooks have no pages, so they don't appear in My Library's page tracker
        "page_count": None,
        "stock": 30,
        "category": "Biography",
        "cover": "educated.jpg",
    },
    {
        "title": "A Brief History of Time",
        "author": "Stephen Hawking",
        "description": "From the Big Bang to black holes, the universe explained for everyday readers.",
        "price": "11.99",
        "product_format": "paperback",
        "page_count": 256,
        "stock": 20,
        "category": "Science",
        "cover": "brief-history-of-time.jpg",
    },

    # ---------- Accessories ----------
    {
        "title": "Lavender Leather Bookmark",
        "author": "",
        "description": "A soft leather bookmark in ReadFast lavender.",
        "price": "6.00",
        "product_format": "accessory",
        "page_count": None,
        "stock": 50,
        "category": "Bookmarks",
        "cover": "bookmark-leather.jpg",
    },
    {
        "title": "Magnetic Page Markers (Set of 6)",
        "author": "",
        "description": "Slim magnetic clips that mark your page without slipping out.",
        "price": "8.50",
        "product_format": "accessory",
        "page_count": None,
        "stock": 60,
        "category": "Bookmarks",
        "cover": "bookmark-magnetic.jpg",
    },
    {
        "title": "Rechargeable Clip-On Reading Light",
        "author": "",
        "description": "A warm, adjustable book light for reading late without waking anyone up.",
        "price": "19.99",
        "product_format": "accessory",
        "page_count": None,
        "stock": 25,
        "category": "Book lights",
        "cover": "reading-light.jpg",
    },
    {
        "title": "ReadFast Canvas Tote",
        "author": "",
        "description": "A sturdy cotton tote with room for three hardcovers and a snack.",
        "price": "14.00",
        "product_format": "accessory",
        "page_count": None,
        "stock": 40,
        "category": "Tote bags",
        "cover": "tote-bag.jpg",
    },

    # ---------- Gifts ----------
    {
        "title": "ReadFast Gift Card (25 EUR)",
        "author": "",
        "description": "Let them choose their next favourite book.",
        "price": "25.00",
        "product_format": "accessory",
        "page_count": None,
        "stock": 999,
        "category": "Gift cards",
        "cover": "gift-card.jpg",
    },
    {
        "title": "Cosy Reading Night Bundle",
        "author": "",
        "description": "A reading light, a bookmark and a tote, gift-wrapped together.",
        "price": "34.99",
        "product_format": "accessory",
        "page_count": None,
        "stock": 15,
        "category": "Bundles",
        "cover": "reading-bundle.jpg",
    },

    # ---------- Early releases (ReadFast Plus only) ----------
    {
        "title": "The Lavender Library",
        "author": "Mila Andreou",
        "description": "A ReadFast exclusive: a bookseller discovers that one shelf in her shop leads somewhere else entirely.",
        "price": "18.99",
        "product_format": "hardcover",
        "page_count": 352,
        "stock": 10,
        "category": "Coming soon",
        "cover": "lavender-library.jpg",
    },
]

# Passwords are not stored here: each one is read from the environment variable named below (set in .env)
DEMO_USERS = [
    {
        "username": "admin_demo",
        "password_variable": "DEMO_ADMIN_PASSWORD",
        "email": "admin@readfast.example",
        "first_name": "Ada",
        "last_name": "Admin",
        "group": "Administrators",
        "is_admin": True,
    },
    {
        "username": "plus_demo",
        "password_variable": "DEMO_PLUS_PASSWORD",
        "email": "plus@readfast.example",
        "first_name": "Petra",
        "last_name": "Plus",
        "group": "ReadFast Plus",
        "is_admin": False,
    },
    {
        "username": "user_demo",
        "password_variable": "DEMO_USER_PASSWORD",
        "email": "user@readfast.example",
        "first_name": "Uma",
        "last_name": "User",
        "group": "Users",
        "is_admin": False,
    },
]

class Command(BaseCommand):
    help = "Creates the ReadFast demo groups, categories, products and accounts"

    def handle(self, *args, **options):
        self.create_groups()
        self.create_categories()
        self.create_items()
        self.create_demo_users()
        self.stdout.write(self.style.SUCCESS("ReadFast demo data is ready."))

    def create_groups(self):
        for group_name in GROUP_NAMES:
            Group.objects.get_or_create(name=group_name)

    def create_categories(self):
        for parent_name, child_names in CATEGORY_TREE:
            if parent_name == "Early releases":
                members_only = True
            else:
                members_only = False

            parent, created = Category.objects.get_or_create(
                name=parent_name,
                defaults={"members_only": members_only},
            )

            for child_name in child_names:
                Category.objects.get_or_create(
                    name=child_name,
                    defaults={"parent": parent, "members_only": members_only},
                )

    def create_items(self):
        covers_folder = os.path.join(settings.BASE_DIR, "seed_data", "covers")

        for data in ITEMS:
            category = Category.objects.get(name=data["category"])

            item, created = Item.objects.get_or_create(
                title=data["title"],
                defaults={
                    "author": data["author"],
                    "description": data["description"],
                    "price": data["price"],
                    "product_format": data["product_format"],
                    "page_count": data["page_count"],
                    "stock": data["stock"],
                    "category": category,
                },
            )

            # Only attach a cover the first time the item is created
            if created:
                cover_path = os.path.join(covers_folder, data["cover"])
                if os.path.exists(cover_path):
                    with open(cover_path, "rb") as cover_file:
                        item.cover.save(data["cover"], File(cover_file), save=True)
                else:
                    self.stdout.write(self.style.WARNING(f"Cover not found: {data['cover']}"))

    def create_demo_users(self):
        for data in DEMO_USERS:
            password = os.environ.get(data["password_variable"], "")

            if User.objects.filter(username=data["username"]).exists():
                self.stdout.write(f"{data['username']} already exists, skipping.")
            elif password == "":
                self.stdout.write(self.style.WARNING(
                    f"{data['password_variable']} is not set in .env, so {data['username']} was not created."
                ))
            else:
                user = User.objects.create_user(
                    username=data["username"],
                    email=data["email"],
                    password=password,
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                )

                # The demo admin can also open the built-in Django admin
                if data["is_admin"] == True:
                    user.is_staff = True
                    user.is_superuser = True
                    user.save()

                group = Group.objects.get(name=data["group"])
                user.groups.add(group)

                Profile.objects.create(user=user, phone="2100000000", address="Athens, Greece")