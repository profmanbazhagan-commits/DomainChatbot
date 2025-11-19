import streamlit as st

st.title("Simple Calculator")

st.write("Enter two numbers and choose an operation.")

# Input fields
num1 = st.number_input("Enter first number", value=0.0, format="%.4f")
num2 = st.number_input("Enter second number", value=0.0, format="%.4f")

# Operation selection
operation = st.selectbox(
    "Select operation",
    ("Add", "Subtract", "Multiply", "Divide")
)

# Compute Result
if st.button("Calculate"):
    if operation == "Add":
        result = num1 + num2
    elif operation == "Subtract":
        result = num1 - num2
    elif operation == "Multiply":
        result = num1 * num2
    elif operation == "Divide":
        if num2 == 0:
            st.error("Cannot divide by zero!")
            result = None
        else:
            result = num1 / num2

    if result is not None:
        st.success(f"Result: **{result}**")
