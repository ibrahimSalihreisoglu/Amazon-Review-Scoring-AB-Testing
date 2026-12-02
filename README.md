
### 1) Amazon Yorum Puanlama & Yorum Sıralama
- Amaç: Ürün puanını zaman ağırlıklı hesaplamak ve yorumları en güvenilir şekilde sıralamak.
- Adımlar:
  - Average Rating ile Time-Weighted Rating karşılaştırması
  - `helpful_no` değişkeninin oluşturulması
  - `score_pos_neg_diff`, `score_average_rating` ve `wilson_lower_bound` hesaplanması
  - Wilson lower bound skoruna göre Top 20 yorumun seçilmesi.
  - Gün aralıkları çakışmayacak şekilde `[0,30)`, `[30,60)`, `[60,90)` ve `90+` olarak tanımlanır; boş aralıklar kalan ağırlıklar üzerinden normalize edilir.
  - Fonksiyonlar global `df` yerine kendilerine verilen veri çerçevesini kullanır.
- Dosyalar:
  - `amazon_review_project.py`
  - `amazon_review.csv`

### 2) A/B Testing: Bidding Yöntemlerinin Dönüşüm Karşılaştırması
- Amaç: Maximum Bidding (Control) ve Average Bidding (Test) yöntemlerinin Purchase (satın alma) ortalamalarını karşılaştırıp istatistiksel olarak anlamlı fark var mı görmek.
- Adımlar:
  - Veri okuma (Excel: Control Group / Test Group)
  - Keşifsel analiz (özet istatistikler, ortalamalar)
  - Varsayım kontrolleri: Normallik (Shapiro), Varyans homojenliği (Levene)
  - Ana karşılaştırma: Welch t-testi ve %95 güven aralığı (eşit varyans varsayımı gerektirmez).
  - Mann–Whitney U yalnızca sıralama/dağılım farkı için duyarlılık analizi olarak raporlanır; ortalama farkı testi gibi yorumlanmaz.
- Dosyalar:
  - `AB_TESTING.py`
  - `ab_testing.xlsx`


## Kurulum

```bash
pip install -r requirements.txt
python amazon_review_project.py
python AB_TESTING.py
```
