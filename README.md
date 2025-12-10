# My Chard Wizard 🚀

**My Chard Wizard**, Streamlit ve Google Gemini AI kullanılarak geliştirilmiş güçlü bir veri görselleştirme asistanıdır. CSV verilerini otomatik olarak analiz etmenizi ve AI kullanarak görsel grafiklerden kod üretmenizi sağlar.

## Özellikler

### 1. 📊 Veri Analizi (CSV)
CSV dosyanızı yükleyin ve Plotly destekli **10 farklı etkileşimli grafik** anında oluşturulsun:
- **Scatter Plot**: İki sayısal değişken arasındaki ilişki.
- **Line Chart**: Trend analizi.
- **Bar Chart**: Kategori karşılaştırması.
- **Box Plot**: Dağılım ve outlier (aykırı değer) analizi.
- **Histogram**: Frekans dağılımı.
- **Violin Plot**: Yoğunluk dağılımı.
- **Density Heatmap**: İki değişkenli yoğunluk haritası.
- **Correlation Heatmap**: Korelasyon matrisi.
- **Area Chart**: Alan grafiği.
- **Pie Chart**: Oransal dağılım.

### 2. 🕵️‍♂️ Grafik Dedektifi (Gemini Vision)
Bir grafik görseli yükleyin, Yapay Zeka (AI) şunları yapsın:
- Görseli **analiz etsin**.
- Referans için **R Kodu** üretsin.
- **Python (Plotly) Kodu** üretsin ve bu kodu çalıştırarak grafiği uygulama içinde **yeniden çizsin**.
- Veriyi görselleştirmek için **2 alternatif grafik türü** önersin.

## Kurulum

1. Bu projeyi indirin.
2. Gerekli kütüphaneleri yükleyin:

```bash
pip install -r requirements.txt
```

## Kullanım

1. Uygulamayı başlatın:

```bash
streamlit run app.py
```

2. Tarayıcınızda açılan sayfada, sol menüden **Google Gemini API Key**'inizi girin (AI özellikleri için gereklidir).
3. Sekmeler arasında geçiş yaparak ister CSV analizi yapın, ister grafik görselleri üzerinde çalışın.

## Gereksinimler

- Python 3.8+
- streamlit
- pandas
- plotly
- google-generativeai
- Pillow
