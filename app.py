import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import google.generativeai as genai
from PIL import Image
import time
import re

# --- Sayfa Ayarları ---
st.set_page_config(
    page_title="ChartData",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- GEMINI FONKSİYONU ---
def get_gemini_response(api_key, image, prompt):
    if not api_key:
        return "⚠️ API Key Eksik"
    
    genai.configure(api_key=api_key)
    # Hata almamak için modelleri sırayla dener
    models = ['models/gemini-2.0-flash', 'models/gemini-flash-latest', 'models/gemini-1.5-flash']
    
    for model_name in models:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content([prompt, image])
            return response.text
        except:
            time.sleep(1)
            continue
    return "❌ Hata: Modeller yanıt vermedi."

# --- Python Kodunu Çalıştırma Fonksiyonu ---
# --- Python Kodunu Çalıştırma Fonksiyonu (DÜZELTİLMİŞ HALİ) ---
def exec_plotly_code(code_str):
    """
    LLM'den gelen Python string'ini çalıştırır ve 'fig' nesnesini döndürür.
    """
    try:
        local_scope = {}
        # Gerekli kütüphaneleri scope'a ekle
        local_scope['pd'] = pd
        local_scope['px'] = px
        local_scope['go'] = go
        local_scope['np'] = np  # Numpy'ı da ekledik, çünkü prompt'ta istiyorsun
        
        exec(code_str, globals(), local_scope)
        
        # Kodun içinde 'fig' adında bir değişken oluşturulmuş olmalı
        if 'fig' in local_scope:
            return local_scope['fig']
        else:
            return None
    except Exception as e:
        # ÖNEMLİ DEĞİŞİKLİK: Hata mesajını return etmek yerine ekrana basıp None dönüyoruz.
        st.error(f"Kod hatası oluştu: {e}") 
        return None

# --- CSV Analiz ---
def analyze_csv_data(df):
    num_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    return num_cols, cat_cols

# --- CSV Grafik Çizim (10 Grafik) ---
def plot_csv_charts(df, num_cols, cat_cols):
    charts = []
    # 1. Scatter
    if len(num_cols) >= 2:
        charts.append((px.scatter(df, x=num_cols[0], y=num_cols[1], title="1. Scatter Plot", template="plotly_dark"), "İki sayısal değişken ilişkisi."))
    # 2. Line
    if len(num_cols) >= 1:
        charts.append((px.line(df, y=num_cols[0], title="2. Line Chart", template="plotly_dark"), "Trend analizi."))
    # 3. Bar
    if len(cat_cols) >= 1 and len(num_cols) >= 1:
        charts.append((px.bar(df.head(20), x=cat_cols[0], y=num_cols[0], title="3. Bar Chart", template="plotly_dark"), "Kategori karşılaştırması."))
    # 4. Box
    if len(num_cols) >= 1:
        charts.append((px.box(df, y=num_cols[0], title="4. Box Plot", template="plotly_dark"), "Dağılım ve outlier analizi."))
    # 5. Histogram
    if len(num_cols) >= 1:
        charts.append((px.histogram(df, x=num_cols[0], title="5. Histogram", template="plotly_dark"), "Frekans dağılımı."))
    # 6. Violin
    if len(num_cols) >= 1:
        charts.append((px.violin(df, y=num_cols[0], box=True, title="6. Violin Plot", template="plotly_dark"), "Yoğunluk dağılımı."))
    # 7. Density Heatmap
    if len(num_cols) >= 2:
        charts.append((px.density_heatmap(df, x=num_cols[0], y=num_cols[1], title="7. Density Heatmap", template="plotly_dark"), "Yoğunluk haritası."))
    # 8. Heatmap
    if len(num_cols) > 1:
        charts.append((px.imshow(df[num_cols].corr(), text_auto=True, title="8. Correlation Heatmap", template="plotly_dark"), "Korelasyon matrisi."))
    # 9. Area
    if len(num_cols) >= 1:
        charts.append((px.area(df, y=num_cols[0], title="9. Area Chart", template="plotly_dark"), "Alan grafiği."))
    # 10. Pie
    if len(cat_cols) >= 1:
        charts.append((px.pie(df.head(10), names=cat_cols[0], title="10. Pie Chart", template="plotly_dark"), "Oransal dağılım."))
        
    return charts

# --- Ana Uygulama ---
def main():
    st.title("DataChart AI ⚙️")
    st.markdown("---")

    with st.sidebar:
        st.header("⚙️ Ayarlar")
        api_key_input = st.text_input("Google Gemini API Key", type="password")
        st.divider()
        

    tab1, tab2 = st.tabs(["📊 Veri Analizi (CSV)", "🕵️‍♂️ Grafik Görseli"])

    # --- TAB 1: CSV ---
    with tab1:
        uploaded_file = st.file_uploader("CSV Yükle", type=["csv"])
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.dataframe(df.head())
                charts = plot_csv_charts(df, *analyze_csv_data(df))
                cols = st.columns(2)
                for i, (fig, desc) in enumerate(charts):
                    with cols[i % 2]:
                        st.plotly_chart(fig, use_container_width=True)
                        st.caption(desc)
            except Exception as e:
                st.error(f"Hata: {e}")

    # --- TAB 2: VISION (GÜNCELLENDİ) ---
    with tab2:
        st.header("R kodunu gör ve grafik çizimlerini incele")
        st.info("Yapay zeka, yüklediğiniz grafik resmini analiz ederek size 10 farklı grafik önerisi sunar. Her grafik için R kodunu da görebilirsiniz!")
        
        uploaded_image = st.file_uploader("Grafik Resmi Yükle", type=["png", 'jpg', 'jpeg'])

        if uploaded_image and st.button("Analiz/Çiz"):
            if not api_key_input:
                st.warning("API Key giriniz!")
            else:
                image = Image.open(uploaded_image)
                st.image(image, width=300, caption="Orijinal Görsel")
                
                with st.spinner("Yapay zeka analiz ediliyor ve grafikler oluşturuluyor...   "):
 # ÖZEL PROMPT: Yapay zekanın hata yapmasını engelleyen garantici versiyon
                    prompt = """
                    Sen uzman bir veri görselleştirme asistanısın.
                    Bu görseli analiz et ve bana TAM 9 TANE farklı grafik önerisi üret.
                    
                    Her grafik için şu formatı KESİNLİKLE bozmadan ver:
                    
                    ---GRAFIK_BASLANGIC---
                    BASLIK: [Grafik Adı]
                    ACIKLAMA: [Kısa Açıklama]
                    R_KODU:
                    ```r
                    # Buraya dummy data ile çalışan R kodu yaz
                    ```
                    PYTHON_KODU:
                    ```python
                    import pandas as pd
                    import plotly.express as px
                    import numpy as np
                    
                    # 1. ADIM: Önce veriyi 'df' isminde MUTLAKA oluştur (Hata almamak için bu şart)
                    # Örnek:
                    data = {
                        'Kategori': ['A', 'B', 'C', 'D', 'E'],
                        'Değer': np.random.randint(10, 100, 5)
                    }
                    df = pd.DataFrame(data)
                    
                    # 2. ADIM: Grafiği çiz ve 'fig' değişkenine ata
                    fig = px.bar(df, x='Kategori', y='Değer', title="Örnek Grafik")
                    ```
                    ---GRAFIK_BITIS---
                    
                    1. Grafik: Görseldeki orijinal grafiğin aynısı olsun.
                    kalan 8 grafik: Farklı türlerde ve farklı veri yapılarında olsun (örneğin scatter, line, pie, histogram, box plot, violin plot, heatmap, area chart vb.)
                    KODLARIN İÇİNDE 'df' TANIMLAMADAN ASLA GRAFİK ÇİZME.
                    """
                    # Gemini'den yanıtı al
                    raw_text = get_gemini_response(api_key_input, image, prompt)
                    
                    # Yanıtı parse et (Regex ile blokları ayır)
                    # Basit split yöntemi
                    blocks = raw_text.split("---GRAFIK_BASLANGIC---")
                    
                    for block in blocks:
                        if "---GRAFIK_BITIS---" in block:
                            # İçeriği temizle
                            content = block.split("---GRAFIK_BITIS---")[0]
                            
                            # Başlık ve Açıklamayı bul
                            title = re.search(r"BASLIK: (.*)", content)
                            desc = re.search(r"ACIKLAMA: (.*)", content)
                            
                            title_text = title.group(1) if title else "Grafik"
                            desc_text = desc.group(1) if desc else ""
                            
                            st.subheader(f"📌 {title_text}")
                            st.write(desc_text)
                            
                            # R Kodunu bul ve göster
                            r_code_match = re.search(r"R_KODU:\s*```r\n(.*?)\n```", content, re.DOTALL)
                            if r_code_match:
                                st.code(r_code_match.group(1), language='r')
                            
                            # Python Kodunu bul, ÇALIŞTIR ve ÇİZ
                            py_code_match = re.search(r"PYTHON_KODU:\s*```python\n(.*?)\n```", content, re.DOTALL)
                            if py_code_match:
                                py_code = py_code_match.group(1)
                                fig = exec_plotly_code(py_code)
                                if fig:
                                    st.plotly_chart(fig, use_container_width=True)
                                else:
                                    st.error("Grafik çizilemedi (Kod hatası).")
                            
                            st.divider()

if __name__ == "__main__":
    main()