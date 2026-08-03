import streamlit as st

st.set_page_config(page_title="عائلات بيت حانون", layout="wide")

st.title("🏡 عائلات بيت حانون")
st.subheader("توثيق تاريخ المدينة وعائلاتها")

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.info("👨‍👩‍👧 أبو هربيد")
    st.info("👨‍👩‍👧 الزعانين")

with col2:
    st.info("👨‍👩‍👧 الكفارنة")
    st.info("👨‍👩‍👧 شبات")

st.markdown("---")
st.caption("© 2026 عائلات بيت حانون")
