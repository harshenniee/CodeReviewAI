import streamlit as st
import asyncio

from app import generate_code


st.set_page_config(
    page_title="CodeReviewAI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 CodeReviewAI")

st.markdown(
"""
Generate production-ready Python code using two collaborating AI agents.

• Coding Agent
• Review Agent

The review agent iteratively reviews the generated implementation until it reaches production quality.
"""
)


problem = st.text_area(

    "Enter Coding Problem",

    placeholder="Example: Write a Python function to merge two sorted arrays.",

    height=150
)



if st.button("Generate Code"):


    if not problem.strip():

        st.warning("Please enter a coding problem.")

        st.stop()



    with st.spinner(

            "Coding Agent and Review Agent are discussing..."

    ):


        conversation, code, approved = (

            asyncio.run(

                generate_code(

                    problem

                )

            )

        )



    st.divider()



    st.subheader(

        "Conversation"

    )



    for msg in conversation:


        with st.expander(

                msg["source"].upper(),

                expanded=False

        ):


            st.write(

                msg["content"]

            )



    st.divider()



    st.subheader(

        "Approved Code"

    )



    if approved:


        st.success(

            "Code Approved"

        )


        st.code(

            code,

            language="python"

        )



        st.download_button(

            label="Download generated_code.py",

            data=code,

            file_name="generated_code.py",

            mime="text/plain"

        )


    else:


        st.error(

            "Review Agent did not approve the implementation."

        )