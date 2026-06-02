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
    "Sélectionne un dossier entier (Chrome/Edge) ou plusieurs fichiers PDF."
)

uploaded = st.file_uploader(
    "Fichiers PDF à normaliser",
    type=["pdf"],
    accept_multiple_files=True,
    label_visibility="collapsed",
)

if not uploaded:
    st.info(
        "📂 **Comment sélectionner tous les fichiers d'un dossier :**\n\n"
        "1. Clique sur **Télécharger**\n"
        "2. **Double-clique** sur ton dossier COA pour entrer dedans\n"
        "3. Fais **Ctrl+A** pour tout sélectionner\n"
        "4. Clique **Ouvrir**"
    )
    st.stop()

st.write(f"**{len(uploaded)} fichier(s) chargé(s)**")

if st.button("🔄 Normaliser", type="primary", use_container_width=True):
    results = []
    progress = st.progress(0, text="Normalisation en cours...")
    total = len(uploaded)

    for i, f in enumerate(uploaded):
        progress.progress((i + 1) / total, text=f"{i + 1}/{total} : {f.name}")
        try:
            reader = PdfReader(BytesIO(f.getvalue()))
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)
            writer.add_metadata({})
            out = BytesIO()
            writer.write(out)
            stem = f.name.rsplit(".", 1)[0]
            results.append({
                "name": stem + ".PDF",
                "bytes": out.getvalue(),
                "status": "ok",
            })
        except Exception as e:
            results.append({"name": f.name, "bytes": None, "status": str(e)})

    progress.empty()
    st.session_state["results"] = results


# ─── Résultats ────────────────────────────────────────────────────────────────
if "results" in st.session_state:
    results = st.session_state["results"]
    ok = [r for r in results if r["status"] == "ok"]
    err = [r for r in results if r["status"] != "ok"]

    st.success(f"✅ {len(ok)} fichier(s) normalisé(s)" + (f" — ⚠️ {len(err)} erreur(s)" if err else ""))

    if err:
        with st.expander(f"❌ {len(err)} erreur(s)"):
            for r in err:
                st.write(f"- `{r['name']}` : {r['status']}")

    if ok:
        st.divider()
        st.subheader("📥 Téléchargements")

        # ZIP global
        zip_buf = BytesIO()
        with zipfile.ZipFile(zip_buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            for r in ok:
                zf.writestr(r["name"], r["bytes"])

        st.download_button(
            label=f"⬇️ Télécharger tous les PDFs ({len(ok)}) en ZIP",
            data=zip_buf.getvalue(),
            file_name="PDFs_normalises.zip",
            mime="application/zip",
            use_container_width=True,
        )

        st.divider()
        st.caption("Ou télécharge fichier par fichier :")

        cols = st.columns(2)
        for i, r in enumerate(ok):
            with cols[i % 2]:
                st.download_button(
                    label=f"⬇️ {r['name']}",
                    data=r["bytes"],
                    file_name=r["name"],
                    mime="application/pdf",
                    use_container_width=True,
                    key=f"dl_{i}",
                )
