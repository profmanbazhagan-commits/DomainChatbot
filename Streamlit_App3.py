import streamlit as st

# ---- Custom CSS Styling ----
st.markdown(
    """
    <style>
    .main {
        background-color: #f2f6ff;
    }
    .stButton>button {
        background-color: #4a90e2;
        color: white;
        border-radius: 10px;
        height: 3em;
        width: 10em;
        border: none;
        font-size: 16px;
        font-weight: 600;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #1c6cd5;
        cursor: pointer;
    }
    .stSelectbox, .stNumberInput {
        font-size: 18px;
    }
    .calc-box {
        background: #ffffff;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0px 4px 20px rgba(0,0,0,0.1);
        margin-top: 30px;
    }
    .result-box {
        background: #dfffe0;
        padding: 15px;
        border-radius: 10px;
        margin-top: 20px;
        text-align: center;
        font-size: 22px;
        font-weight: bold;
        color: #146314;
        border: 2px solid #24b524;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---- App Title ----
st.markdown("<h1 style='text-align:center; color:#2b4eff;'>🧮 Stylish Calculator</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align:center; color:#5c6f91;'>A modern, colorful Streamlit application</h4>", unsafe_allow_html=True)

st.markdown("<div class='calc-box'>", unsafe_allow_html=True)

# ---- Inputs ----
st.markdown("### 🔢 Enter your numbers")
num1 = st.number_input("First Number", value=0.0)
num2 = st.number_input("Second Number", value=0.0)

st.markdown("### 🔧 Choose Operation")
operation = st.selectbox(
    "Operation",
    ("➕ Add", "➖ Subtract", "✖️ Multiply", "➗ Divide")
)

# ---- Calculate Button ----
calculate = st.button("✨ Calculate")

# ---- Result Logic ----
if calculate:
    if "Add" in operation:
        result = num1 + num2
    elif "Subtract" in operation:
        result = num1 - num2
    elif "Multiply" in operation:
        result = num1 * num2
    elif "Divide" in operation:
        if num2 == 0:
            st.error("❌ Cannot divide by zero!")
            result = None
        else:
            result = num1 / num2

    if result is not None:
        st.markdown(
            f"<div class='result-box'>Result: {result}</div>",
            unsafe_allow_html=True
        )

st.markdown("</div>", unsafe_allow_html=True)
