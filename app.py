import time
import streamlit as st
import search as s

st.title("AI Property Search Assistant")
st.caption("Demo: listings sample data hain, asli nahi.")
if not s.client:
    st.warning("GEMINI_API_KEY set nahi hai. Abhi sirf basic (regex) search chal raha hai.")

q = st.text_input("Kya chahiye?", placeholder="Noida mein 50 lakh tak 2BHK metro ke paas")
if q:
    start = time.time()
    try:
        filters, rows, text = s.search(q)
    except Exception as e:
        st.error(f"Error: {e}")
        st.stop()
    st.write(text)
    st.caption(f"{time.time() - start:.1f} sec")
    with st.expander("Samjhe gaye filters"):
        st.json(filters)
    if rows:
        st.dataframe(rows, hide_index=True)
