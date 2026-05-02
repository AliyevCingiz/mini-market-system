# 🛒 Fayl əsaslı Mini Mağaza Sistemi

Python 3.x ilə yazılmış, verilənlər bazasız (yalnız JSON/log faylları) konsol mağaza sistemi.

---

## 🚀 İşə Salma

```bash
python main.py
```

> Tələb: Python 3.7+  
> Əlavə kitabxana lazım deyil — yalnız standart `json`, `os`, `time`, `csv`, `datetime` modülləri.

---

## 👤 Default İstifadəçi

| İstifadəçi adı | Parol | Balans |
|----------------|-------|--------|
| student1       | 1234  | 200₼   |

---

## 📁 Fayl Strukturu

```
minimarket/
├── main.py                        ← Əsas proqram
├── README.md                      ← Bu fayl
├── data/
│   ├── users.json                 ← İstifadəçi məlumatları
│   ├── products.json              ← Kateqoriya və məhsullar
│   ├── basket_<username>.json     ← Gözləyən səbət
│   ├── favorites_<username>.json  ← Favorit məhsullar
│   ├── purchases_<username>.json  ← Tamamlanmış alışlar
│   ├── history_<username>.log     ← Hadisə jurnalı
│   └── basket_<username>_export.csv  ← CSV export (isteğe bağlı)
```

> Bütün fayllar proqram ilk dəfə işə düşəndə avtomatik yaranır.

---

## 📋 Menyu Strukturu

```
GİRİŞ → İstifadəçi adı + Parol
         └─ 3 yanlış cəhd → 10 saniyə kilidlənmə

ƏSAS MENYU
  1) Kateqoriyalar
     └─ Kateqoriya seç → Məhsullar siyahısı → Məhsul seç
        └─ Miqdar daxil et → B (Səbət) | F (Favorit) | X (Geri)
  2) Səbətim
     └─ list | qty <id> <yeni> | remove <id> | clear | checkout | back
  3) Favoritlərim
     └─ Siyahını gör | Səbətə əlavə et | Sil
  4) Tarixçə (son 20 hadisə)
  5) Ayarlar (şifrə dəyişmə)
  6) Balansı göstər / artır
  7) Səbəti CSV-ə export et
  0) Çıxış
```

---

## 🗂️ Fayl Formatları

### users.json
```json
[
  {
    "username": "student1",
    "password": "1234",
    "balance": 200.0,
    "failed_attempts": 0,
    "lock_until": null
  }
]
```

### products.json
```json
{
  "Geyimlər": [
    { "id": 1, "name": "T-Shirt", "price": 12.50, "stock": 20 }
  ]
}
```

### basket_student1.json
```json
[
  {"category": "Geyimlər", "product": "T-Shirt", "unit": 12.50, "qty": 2, "line_total": 25.00}
]
```

### purchases_student1.json
```json
[
  {
    "ts": "2025-10-25T13:25:40",
    "items": [...],
    "total": 60.00
  }
]
```

### history_student1.log
```
[2025-10-25 13:18:01] LOGIN_FAIL (wrong password) — cəhd 1/3
[2025-10-25 13:18:09] LOGIN_FAIL → COOLDOWN 10s
[2025-10-25 13:18:20] LOGIN_SUCCESS
[2025-10-25 13:20:12] BASKET_ADD (Geyimlər/T-Shirt x2)
[2025-10-25 13:22:33] FAVORITE_ADD (Elektronika/Powerbank)
[2025-10-25 13:24:10] CHECKOUT_SUCCESS total=60.00 | balance: 200.00 → 140.00
```

---

## 🎬 Ssenari 1 — Login + Alış + Çıxış

```
1. Proqramı işə sal: python main.py
2. İstifadəçi adı: student1
3. Yanlış parol 3 dəfə daxil et → 10 saniyə gözlə
4. Doğru parol: 1234
5. Menyu: 1 → Kateqoriyalar → Geyimlər
6. T-Shirt seç → Miqdar: 2 → B (Səbətə)
7. Menyu: 2 → Səbətim → checkout
8. Balans: 200₼ → 175₼ (25₼ çıxıldı)
9. Menyu: 4 → Tarixçəni yoxla
10. 0 → Çıxış
```

## 🎬 Ssenari 2 — Favorit → Səbət + Şifrə dəyişmə

```
1. Giriş: student1 / 1234
2. Menyu: 1 → Elektronika → Qulaqlıq → F (Favoritə)
3. Menyu: 3 → Favoritlərim → 1 (Səbətə əlavə) → miqdar: 1
4. Menyu: 2 → Səbətim → checkout
5. Menyu: 5 → Ayarlar → köhnə: 1234 → yeni: abcd → təsdiq: abcd
6. 0 → Çıxış
7. Yenidən giriş: student1 / abcd → ✅ uğurlu
```

---

## ✨ Bonus Xüsusiyyətlər

| Bonus | Tətbiq |
|-------|--------|
| Balans artırma (top-up) | Menyu 6-da mövcuddur |
| Stok izləmə | Hər məhsulun `stock` sahəsi var; tükənəndə alış bloklanır |
| CSV Export | Menyu 7 ilə səbəti `.csv` faylına ixrac et |

---

## ⚙️ Texniki Qeydlər

- Bütün `data/` faylları mövcud deyilsə default dəyərlərlə avtomatik yaranır
- Fayl oxuma xətası halında proqram çökmür, default boş dəyər istifadə edir
- Bütün məbləğlər `round(..., 2)` ilə hesablanır
- Stok məhsul səbətə əlavə ediləndə azalır (checkout deyil, seçim zamanı)
