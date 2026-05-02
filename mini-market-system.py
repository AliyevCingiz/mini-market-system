import json
import os
import time
import sys
import csv
from datetime import datetime, timedelta


DATA_DIR          = "data"
USERS_FILE        = os.path.join(DATA_DIR, "users.json")
PRODUCTS_FILE     = os.path.join(DATA_DIR, "products.json")
MAX_ATTEMPTS      = 3
COOLDOWN_SECONDS  = 10
MIN_PASSWORD_LEN  = 4



def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def basket_file(username):
    return os.path.join(DATA_DIR, f"basket_{username}.json")

def favorites_file(username):
    return os.path.join(DATA_DIR, f"favorites_{username}.json")

def purchases_file(username):
    return os.path.join(DATA_DIR, f"purchases_{username}.json")

def history_file(username):
    return os.path.join(DATA_DIR, f"history_{username}.log")

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def log_event(username, message):
    path = history_file(username)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")



DEFAULT_USERS = [
    {
        "username": "student1",
        "password": "1234",
        "balance": 200.0,
        "failed_attempts": 0,
        "lock_until": None
    }
]

DEFAULT_PRODUCTS = {
    "Geyimlər": [
        {"id": 1, "name": "T-Shirt",   "price": 12.50, "stock": 20},
        {"id": 2, "name": "Hoodie",    "price": 45.00, "stock": 15},
        {"id": 3, "name": "Jeans",     "price": 60.00, "stock": 10},
        {"id": 4, "name": "Palto",     "price": 120.00,"stock": 5}
    ],
    "Elektronika": [
        {"id": 1, "name": "Qulaqlıq",  "price": 35.00, "stock": 25},
        {"id": 2, "name": "Powerbank", "price": 25.00, "stock": 30},
        {"id": 3, "name": "Siçan",     "price": 15.00, "stock": 40},
        {"id": 4, "name": "Klaviatura","price": 55.00, "stock": 18}
    ],
    "Kitablar": [
        {"id": 1, "name": "Algorithms 101", "price": 20.00, "stock": 50},
        {"id": 2, "name": "Clean Code",     "price": 55.00, "stock": 30},
        {"id": 3, "name": "Python Basics",  "price": 30.00, "stock": 45},
        {"id": 4, "name": "Data Structures","price": 40.00, "stock": 20}
    ],
    "Aksesuarlar": [
        {"id": 1, "name": "Saat",    "price": 80.00, "stock": 12},
        {"id": 2, "name": "Kəmər",   "price": 18.00, "stock": 35},
        {"id": 3, "name": "Cüzdan",  "price": 25.00, "stock": 28},
        {"id": 4, "name": "Çanta",   "price": 65.00, "stock": 15}
    ]
}

def init_files():
    ensure_data_dir()
    if not os.path.exists(USERS_FILE):
        save_json(USERS_FILE, DEFAULT_USERS)
    if not os.path.exists(PRODUCTS_FILE):
        save_json(PRODUCTS_FILE, DEFAULT_PRODUCTS)



def load_users():
    return load_json(USERS_FILE, DEFAULT_USERS)

def save_users(users):
    save_json(USERS_FILE, users)

def find_user(users, username):
    for u in users:
        if u["username"] == username:
            return u
    return None

def update_user(users, username, **kwargs):
    for u in users:
        if u["username"] == username:
            u.update(kwargs)
    save_users(users)



def clear():
    os.system("cls" if os.name == "nt" else "clear")

def hr(char="═", width=58):
    print(char * width)

def header(title):
    hr()
    print(f"  {title}")
    hr()

def pause():
    input("\n  [Enter ilə davam edin...]")

def countdown(seconds):
    for i in range(seconds, 0, -1):
        sys.stdout.write(f"\r  ⏳  Gözləyin: {i:2d} saniyə qalır...  ")
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write("\r" + " " * 50 + "\r")
    sys.stdout.flush()



def login():
    while True:
        clear()
        header("🛒  MİNİ MAĞAZA SİSTEMİ  —  GİRİŞ")
        username = input("\n  👤 İstifadəçi adı: ").strip()
        users = load_users()
        user = find_user(users, username)

        if not user:
            print("  ❌  Bu istifadəçi mövcud deyil.")
            pause()
            continue

        if user.get("lock_until"):
            lock_time = datetime.fromisoformat(user["lock_until"])
            remaining = (lock_time - datetime.now()).total_seconds()
            if remaining > 0:
                print(f"\n  🔒  Hesab kilidlidir.")
                countdown(int(remaining) + 1)
                update_user(users, username, failed_attempts=0, lock_until=None)
                users = load_users()
                user = find_user(users, username)

        attempts = user.get("failed_attempts", 0)
        while attempts < MAX_ATTEMPTS:
            password = input(f"\n  🔑 Parol ({MAX_ATTEMPTS - attempts} cəhd qalır): ").strip()
            if password == user["password"]:
                update_user(users, username, failed_attempts=0, lock_until=None)
                log_event(username, "LOGIN_SUCCESS")
                print("\n  ✅  Giriş uğurlu!")
                time.sleep(0.8)
                return username
            else:
                attempts += 1
                update_user(users, username, failed_attempts=attempts)
                users = load_users()
                log_event(username, f"LOGIN_FAIL (wrong password) — cəhd {attempts}/{MAX_ATTEMPTS}")
                print(f"  ❌  Yanlış parol! ({attempts}/{MAX_ATTEMPTS})")

                if attempts >= MAX_ATTEMPTS:
                    lock_until = (datetime.now() + timedelta(seconds=COOLDOWN_SECONDS)).isoformat()
                    update_user(users, username, lock_until=lock_until)
                    log_event(username, f"LOGIN_FAIL → COOLDOWN {COOLDOWN_SECONDS}s")
                    print(f"\n  🔒  3 yanlış cəhd! {COOLDOWN_SECONDS} saniyə gözləyin.")
                    countdown(COOLDOWN_SECONDS)
                    update_user(load_users(), username, failed_attempts=0, lock_until=None)
                    break


def load_products():
    return load_json(PRODUCTS_FILE, DEFAULT_PRODUCTS)

def save_products(products):
    save_json(PRODUCTS_FILE, products)

def find_product_in_category(products, category, product_id):
    items = products.get(category, [])
    for item in items:
        if item["id"] == product_id:
            return item
    return None


def load_basket(username):
    return load_json(basket_file(username), [])

def save_basket(username, basket):
    save_json(basket_file(username), basket)

def basket_total(basket):
    return sum(item["line_total"] for item in basket)

def add_to_basket(username, category, product, qty):
    basket = load_basket(username)
    line_total = round(product["price"] * qty, 2)

    for item in basket:
        if item["category"] == category and item["product"] == product["name"]:
            item["qty"] += qty
            item["line_total"] = round(item["unit"] * item["qty"], 2)
            save_basket(username, basket)
            log_event(username, f"BASKET_ADD ({category}/{product['name']} x{qty})")
            return
    basket.append({
        "category": category,
        "product": product["name"],
        "unit": product["price"],
        "qty": qty,
        "line_total": line_total
    })
    save_basket(username, basket)
    log_event(username, f"BASKET_ADD ({category}/{product['name']} x{qty})")


def load_favorites(username):
    return load_json(favorites_file(username), [])

def save_favorites(username, favs):
    save_json(favorites_file(username), favs)

def add_to_favorites(username, category, product):
    favs = load_favorites(username)
    for f in favs:
        if f["category"] == category and f["id"] == product["id"]:
            print("  ⚠️   Bu məhsul artıq Favoritlərinizdədir.")
            return
    favs.append({"category": category, "id": product["id"],
                "name": product["name"], "price": product["price"]})
    save_favorites(username, favs)
    log_event(username, f"FAVORITE_ADD ({category}/{product['name']})")
    print("  ⭐  Favoritlərə əlavə edildi!")


def categories_menu(username):
    products = load_products()
    categories = list(products.keys())

    while True:
        clear()
        header("📦  KATEQORİYALAR")
        for i, cat in enumerate(categories, 1):
            count = len(products[cat])
            print(f"  {i})  {cat}  ({count} məhsul)")
        print("\n  0)  Geri")
        choice = input("\n  Seçim: ").strip()

        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(categories):
            products_menu(username, categories[int(choice)-1])

def products_menu(username, category):
    products_data = load_products()
    items = products_data.get(category, [])

    while True:
        clear()
        header(f"🗂️   {category}")
        print(f"  {'ID':<5} {'Məhsul':<20} {'Qiymət':>10}  {'Stok':>6}")
        hr("─")
        for item in items:
            stock_str = f"{item.get('stock', '∞')} ədəd"
            print(f"  {item['id']:<5} {item['name']:<20} {item['price']:>9.2f}₼  {stock_str:>8}")
        print("\n  0)  Geri")
        choice = input("\n  Məhsul ID seçin: ").strip()

        if choice == "0":
            return
        if choice.isdigit():
            pid = int(choice)
            product = find_product_in_category(products_data, category, pid)
            if product:
                product_action(username, category, product)
            else:
                print("  ❌  Yanlış ID.")
                time.sleep(0.8)

def product_action(username, category, product):
    while True:
        clear()
        header(f"🛍️   {product['name']}")
        print(f"  Kateqoriya : {category}")
        print(f"  Qiymət    : {product['price']:.2f}₼")
        print(f"  Stok      : {product.get('stock', '∞')} ədəd")
        hr("─")
        qty_str = input("\n  Miqdar daxil edin (müsbət tam ədəd): ").strip()
        if not qty_str.isdigit() or int(qty_str) <= 0:
            print("  ❌  Miqdar müsbət tam ədəd olmalıdır!")
            time.sleep(1)
            continue

        qty = int(qty_str)
        stock = product.get("stock", 9999)
        if qty > stock:
            print(f"  ❌  Yalnız {stock} ədəd stokda var!")
            time.sleep(1)
            continue

        line_total = round(product["price"] * qty, 2)
        print(f"\n  Məbləğ: {product['price']:.2f}₼ × {qty} = {line_total:.2f}₼")
        hr("─")
        print("  B)  Səbətə əlavə et")
        print("  F)  Favoritlərə əlavə et")
        print("  X)  Geri")
        action = input("\n  Seçim: ").strip().upper()

        if action == "B":
            add_to_basket(username, category, product, qty)

            products_data = load_products()
            for item in products_data[category]:
                if item["id"] == product["id"]:
                    item["stock"] = max(0, item.get("stock", 0) - qty)
            save_products(products_data)
            print("  🛒  Səbətə əlavə edildi!")
            time.sleep(0.8)
            return
        elif action == "F":
            add_to_favorites(username, category, product)
            time.sleep(0.8)
            return
        elif action == "X":
            return


def basket_menu(username):
    while True:
        clear()
        header("🛒  SƏBƏTİM")
        basket = load_basket(username)

        if not basket:
            print("  Səbətiniz boşdur.")
        else:
            print(f"  {'#':<4} {'Məhsul':<20} {'Qiymət':>8}  {'Miqdar':>6}  {'Cəm':>9}")
            hr("─")
            for i, item in enumerate(basket, 1):
                print(f"  {i:<4} {item['product']:<20} {item['unit']:>7.2f}₼  "
                    f"{item['qty']:>6}  {item['line_total']:>8.2f}₼")
            hr("─")
            print(f"  {'ÜMUMI:':>43} {basket_total(basket):>8.2f}₼")

        print("\n  Əmrlər: list | qty <id> <yeni_miqdar> | remove <id> | clear | checkout | back")
        cmd = input("\n  > ").strip().lower()

        if cmd == "back" or cmd == "0":
            return
        elif cmd == "list":
            continue
        elif cmd == "clear":
            save_basket(username, [])
            print("  ✅  Səbət təmizləndi.")
            time.sleep(0.8)
        elif cmd.startswith("remove "):
            parts = cmd.split()
            if len(parts) == 2 and parts[1].isdigit():
                idx = int(parts[1]) - 1
                basket = load_basket(username)
                if 0 <= idx < len(basket):
                    removed = basket.pop(idx)
                    save_basket(username, basket)
                    print(f"  ✅  '{removed['product']}' silindi.")
                else:
                    print("  ❌  Yanlış ID.")
            time.sleep(0.8)
        elif cmd.startswith("qty "):
            parts = cmd.split()
            if len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit():
                idx = int(parts[1]) - 1
                new_qty = int(parts[2])
                basket = load_basket(username)
                if 0 <= idx < len(basket) and new_qty > 0:
                    basket[idx]["qty"] = new_qty
                    basket[idx]["line_total"] = round(basket[idx]["unit"] * new_qty, 2)
                    save_basket(username, basket)
                    print("  ✅  Miqdar yeniləndi.")
                else:
                    print("  ❌  Yanlış dəyər.")
            time.sleep(0.8)
        elif cmd == "checkout":
            do_checkout(username)

def do_checkout(username):
    basket = load_basket(username)
    if not basket:
        print("  ⚠️   Səbət boşdur!")
        time.sleep(1)
        return

    total = basket_total(basket)
    users = load_users()
    user = find_user(users, username)
    balance = user["balance"]

    clear()
    header("💳  CHECKOUT")
    print(f"  Səbət cəmi : {total:.2f}₼")
    print(f"  Balansınız : {balance:.2f}₼")
    hr("─")

    if balance >= total:
        new_balance = round(balance - total, 2)
        update_user(users, username, balance=new_balance)

        purchases = load_json(purchases_file(username), [])
        purchases.append({
            "ts": datetime.now().isoformat(),
            "items": basket,
            "total": total
        })
        save_json(purchases_file(username), purchases)
        save_basket(username, [])
        log_event(username, f"CHECKOUT_SUCCESS total={total:.2f} | balance: {balance:.2f} → {new_balance:.2f}")

        print(f"  ✅  Alış uğurlu!")
        print(f"  Yeni balansınız: {new_balance:.2f}₼")
    else:
        shortage = round(total - balance, 2)
        log_event(username, f"CHECKOUT_FAIL (insufficient balance) needed={total:.2f} balance={balance:.2f}")
        print(f"  ❌  Balans kifayət etmir! {shortage:.2f}₼ çatışmır.")
        print(f"  Səbət dəyişməz qalır.")

    pause()


def favorites_menu(username):
    while True:
        clear()
        header("⭐  FAVORİTLƏRİM")
        favs = load_favorites(username)

        if not favs:
            print("  Favorit siyahınız boşdur.")
        else:
            print(f"  {'#':<4} {'Məhsul':<20} {'Kateqoriya':<15} {'Qiymət':>8}")
            hr("─")
            for i, f in enumerate(favs, 1):
                print(f"  {i:<4} {f['name']:<20} {f['category']:<15} {f['price']:>7.2f}₼")

        print("\n  1) Favoritdən Səbətə əlavə et")
        print("  2) Favoritdən sil")
        print("  0) Geri")
        choice = input("\n  Seçim: ").strip()

        if choice == "0":
            return
        elif choice == "1" and favs:
            idx_str = input("  Hansı? (# nömrəsi): ").strip()
            if idx_str.isdigit() and 1 <= int(idx_str) <= len(favs):
                fav = favs[int(idx_str)-1]
                qty_str = input(f"  '{fav['name']}' üçün miqdar: ").strip()
                if qty_str.isdigit() and int(qty_str) > 0:
                    pseudo_product = {"id": fav["id"], "name": fav["name"],
                                    "price": fav["price"], "stock": 9999}
                    add_to_basket(username, fav["category"], pseudo_product, int(qty_str))
                    print("  ✅  Səbətə əlavə edildi!")
                else:
                    print("  ❌  Yanlış miqdar.")
            time.sleep(0.8)
        elif choice == "2" and favs:
            idx_str = input("  Hansını silmək istəyirsiniz? (# nömrəsi): ").strip()
            if idx_str.isdigit() and 1 <= int(idx_str) <= len(favs):
                removed = favs.pop(int(idx_str)-1)
                save_favorites(username, favs)
                log_event(username, f"FAVORITE_REMOVE ({removed['name']})")
                print(f"  ✅  '{removed['name']}' favoritlərdən silindi.")
            time.sleep(0.8)


def history_menu(username):
    clear()
    header("📋  TARİXÇƏ  (son 20 hadisə)")
    path = history_file(username)
    if not os.path.exists(path):
        print("  Hələ heç bir hadisə qeyd edilməyib.")
    else:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        last = lines[-20:] if len(lines) > 20 else lines
        for line in last:
            print(" ", line.rstrip())
    pause()


def settings_menu(username):
    clear()
    header("⚙️   AYARLAR  —  Şifrə dəyişmə")
    users = load_users()
    user = find_user(users, username)

    old_pw = input("\n  Köhnə şifrəni daxil edin: ").strip()
    if old_pw != user["password"]:
        log_event(username, "PASSWORD_CHANGE_FAIL (wrong old password)")
        print("  ❌  Köhnə şifrə yanlışdır!")
        pause()
        return

    new_pw = input("  Yeni şifrəni daxil edin: ").strip()
    if len(new_pw) < MIN_PASSWORD_LEN:
        print(f"  ❌  Şifrə ən azı {MIN_PASSWORD_LEN} simvol olmalıdır!")
        pause()
        return

    confirm_pw = input("  Yeni şifrəni təsdiqləyin: ").strip()
    if new_pw != confirm_pw:
        print("  ❌  Şifrələr uyğun gəlmir!")
        pause()
        return

    update_user(users, username, password=new_pw)
    log_event(username, "PASSWORD_CHANGED")
    print("  ✅  Şifrəniz uğurla dəyişdirildi!")
    pause()


def show_balance(username):
    clear()
    header("💰  BALANSIM")
    users = load_users()
    user = find_user(users, username)
    print(f"\n  Cari balansınız: {user['balance']:.2f}₼\n")

    top_str = input("  Balans artırmaq istəyirsiniz? (məbləğ daxil edin və ya Enter): ").strip()
    if top_str:
        try:
            amount = float(top_str)
            if amount > 0:
                new_balance = round(user["balance"] + amount, 2)
                update_user(users, username, balance=new_balance)
                log_event(username, f"BALANCE_TOPUP +{amount:.2f}₼ → {new_balance:.2f}₼")
                print(f"  ✅  {amount:.2f}₼ əlavə edildi. Yeni balans: {new_balance:.2f}₼")
            else:
                print("  ❌  Müsbət məbləğ daxil edin.")
        except ValueError:
            print("  ❌  Yanlış dəyər.")
    pause()


def export_basket_csv(username):
    basket = load_basket(username)
    if not basket:
        print("  ⚠️   Səbət boşdur, export ediləcək məlumat yoxdur.")
        return
    path = os.path.join(DATA_DIR, f"basket_{username}_export.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["category", "product", "unit", "qty", "line_total"])
        writer.writeheader()
        writer.writerows(basket)
    print(f"  ✅  Səbət CSV-ə export edildi: {path}")


def main_menu(username):
    while True:
        clear()
        users = load_users()
        user = find_user(users, username)
        basket = load_basket(username)
        basket_count = len(basket)

        header(f"🛒  MİNİ MAĞAZA  —  Salam, {username}!")
        print(f"  💰 Balans: {user['balance']:.2f}₼    🛒 Səbətdə: {basket_count} məhsul")
        hr("─")
        print("  1)  📦  Kateqoriyalar")
        print("  2)  🛒  Səbətim")
        print("  3)  ⭐  Favoritlərim")
        print("  4)  📋  Tarixçə")
        print("  5)  ⚙️   Ayarlar (şifrə dəyişmə)")
        print("  6)  💰  Balansımı göstər / artır")
        print("  7)  📥  Səbəti CSV-ə export et")
        hr("─")
        print("  0)  🚪 Çıxış")
        choice = input("\n  Seçim: ").strip()

        if   choice == "1": categories_menu(username)
        elif choice == "2": basket_menu(username)
        elif choice == "3": favorites_menu(username)
        elif choice == "4": history_menu(username)
        elif choice == "5": settings_menu(username)
        elif choice == "6": show_balance(username)
        elif choice == "7":
            export_basket_csv(username)
            pause()
        elif choice == "0":
            clear()
            print("\n  👋  Görüşənədək!\n")
            sys.exit(0)


def main():
    init_files()
    clear()
    username = login()
    main_menu(username)

if __name__ == "__main__":
    main()
