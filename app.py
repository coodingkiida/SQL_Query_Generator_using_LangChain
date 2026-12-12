
import streamlit as st
from sql_generator import SQLGenerator


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI SQL Generator",
    page_icon="🤖",
    layout="centered"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

.block-container {
    max-width: 950px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #F8FAFC !important;
}

p, label {
    color: #CBD5E1;
}

.stTextArea textarea {
    background-color: #17243A;
    color: white;
    border: 1px solid #334155;
    border-radius: 10px;
    font-size: 16px;
}

.stButton button {
    background-color: #2563EB;
    color: white;
    border: none;
    border-radius: 9px;
    height: 45px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #1D4ED8;
    color: white;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    "<h1 style='text-align:center;'>🤖 AI SQL Generator</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:#94A3B8;'>"
    "Ask questions in plain English. Get SQL and results instantly."
    "</p>",
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# USER INPUT
# ==========================================

st.subheader("Ask your database")

question = st.text_area(
    "Enter your question",
    placeholder="Example: Show the top 5 highest-paid employees.",
    height=110
)


# ==========================================
# GENERATE SQL AND EXECUTE
# ==========================================

if st.button("⚡ Generate SQL & Execute", use_container_width=True):

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        generator = None

        try:

            with st.spinner("Generating SQL and fetching results..."):

                generator = SQLGenerator()

                sql_query, df = generator.generate_and_execute(
                    question.strip()
                )

            st.success("Query executed successfully!")

            # Generated SQL
            st.subheader("Generated SQL")

            st.code(
                sql_query,
                language="sql"
            )

            # Query output
            st.subheader("Query Output")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            # Record count
            st.caption(
                f"Total records returned: {len(df)}"
            )

        except Exception as e:

            st.error(f"Error: {str(e)}")

        finally:

            if generator is not None:
                generator.db.conn.close()


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<p style='text-align:center;color:#64748B;font-size:12px;'>"
    "Powered by Python • MySQL • Gemini AI • LangChain"
    "</p>",
    unsafe_allow_html=True
)
