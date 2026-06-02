from io import BytesIO
import zipfile
import streamlit as st
from pypdf import PdfReader, PdfWriter

st.set_page_config(
    page_title="Normalisation PDF — Posit Connect",
    page_icon="🔧",
    layout="centered",
)

st.title("🔧 Normalisation PDF")
st.caption(
    "Reconstruit les PDFs pour éviter les blocages WAF lors de l'upload sur Posit Connect. "
    "Télécharge le ZIP puis uploade les fichiers normalisés dans l'application principale."
)

uploaded = st.file_uploader(
    "Fichiers PDF à normaliser",
    type=["pdf"],
    accept_multiple_files=True,
)

if not uploaded:
    st.info("Glisse-dépose tes fichiers PDF ou clique sur Browse.")
    st.stop()

st.write(f"**{len(uploaded)} fichier(s) chargé(s)**")

if st.button("🔄 Normaliser et télécharger le ZIP", type="primary"):
    zip_buf = BytesIO()
    logs = []

    with zipfile.ZipFile(zip_buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        progress = st.progress(0, text="Normalisation en cours...")
        total = len(uploaded)

        for i, f in enumerate(uploaded):
            progress.progress((i + 1) / total, text=f"Traitement {i + 1}/{total} : {f.name}")
            try:
                reader = PdfReader(BytesIO(f.getvalue()))
                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)
                writer.add_metadata({})

                out = BytesIO()
                writer.write(out)

                # Conserve l'extension en majuscule
                stem = f.name.rsplit(".", 1)[0]
                out_name = stem + ".PDF"
                zf.writestr(out_name, out.getvalue())
                logs.append(("✓", f.name, "OK"))
            except Exception as e:
                logs.append(("✗", f.name, str(e)))

        progress.empty()

    st.success("Normalisation terminée !")

    # Journal
    for icon, name, status in logs:
        st.write(f"{icon} `{name}` — {status}")

    st.download_button(
        label="⬇️ Télécharger les PDFs normalisés (.zip)",
        data=zip_buf.getvalue(),
        file_name="PDFs_normalises.zip",
        mime="application/zip",
        type="primary",
    )
