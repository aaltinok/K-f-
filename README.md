# Bitkisel Mürekkep Laboratuvarı (Streamlit)

Geleneksel Anadolu bitkisel mürekkeplerinin (meşe mazısı, nar kabuğu, ceviz kabuğu) selülozik yüzeyde küf gelişimine etkisini inceleyen TÜBİTAK 2204 projesinin etkileşimli deney ve analiz uygulaması.

## Yerelde çalıştırma
    pip install -r requirements.txt
    streamlit run murekkep_lab.py
Yerelde verilerin CSV dosyalarına kalıcı yazılması için: `MUREKKEP_KALICI=1 streamlit run murekkep_lab.py`

## Streamlit Community Cloud
1. Bu klasörü GitHub'a yükle (`murekkep_lab.py`, `requirements.txt`, `.streamlit/config.toml`).
2. share.streamlit.io > New app > depoyu seç > Main file: `murekkep_lab.py`.
3. Bulutta dosya sistemi geçicidir ve oturumlar arasında paylaşılır. Bu yüzden uygulama bulutta veriyi diske yazmaz,
   yalnızca oturum belleğinde tutar. Çıkmadan önce kenar çubuğundan **Tüm verileri indir (.zip)**, dönünce **Yedeği geri yükle**.
4. Gerçek öğrenci verisi ve görüşme kayıtları için uygulamayı **özel (private)** yayınla.

## Önemli
Varsayılan veriler SUNİ (model) verisidir ve her yerde işaretlenir. Rapora yalnızca kendi ölçtüğün gerçek verileri koy.
