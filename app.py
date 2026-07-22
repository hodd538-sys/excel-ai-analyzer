import streamlit as st
import pandas as pd
import google.generativeai as genai
import os

# ضبط عنوان الصفحة
st.set_page_config(page_title="محلل بيانات المبيعات والمشتريات", layout="wide")

st.title("📊 تطبيق تحليل المبيعات والمشتريات بالذكاء الاصطناعي")

# إدخال مفتاح API لـ Gemini (يمكن وضعه في البيئة أو إدخاله في التطبيق)
api_key = os.environ.get("GEMINI_API_KEY") or st.sidebar.text_input("أدخل GEMINI API Key:", type="password")

if api_key:
    genai.configure(api_key=api_key)

# رفع ملف Excel
uploaded_file = st.file_uploader("قم برفع ملف Excel (يحتوي على بيانات المبيعات والمشتريات)", type=["xlsx", "xls"])

if uploaded_file and api_key:
    try:
        # قراءة جميع الصفحات (Sheets)
        excel_data = pd.read_excel(uploaded_file, sheet_name=None)
        
        st.success("تم رفع الملف بنجاح!")
        
        # عرض ملخص الصفحات
        summary_text = ""
        for sheet_name, df in excel_data.items():
            st.subheader(f"📄 ورقة العمل: {sheet_name}")
            st.dataframe(df.head(5)) # عرض أول 5 صفوف
            
            # تجهيز ملخص نصي لإرساله للذكاء الاصطناعي
            summary_text += f"\n--- Sheet: {sheet_name} ---\n"
            summary_text += f"Columns: {list(df.columns)}\n"
            summary_text += f"Data Summary:\n{df.describe(include='all').to_string()}\n"

        # قسم التفاعل مع الذكاء الاصطناعي
        st.hr()
        st.header("🤖 سؤال الذكاء الاصطناعي وطلب الإرشادات")
        
        user_query = st.text_area(
            "ما هو سؤالك حول المبيعات والمشتريات؟ (مثال: قارن بين أرباح المبيعات وتكاليف المشتريات، أو قدم إرشادات لتقليل التكاليف)",
            height=100
        )
        
        if st.button("تحليل البيانات"):
            if user_query:
                with st.spinner("جاري تحليل البيانات بواسطة الذكاء الاصطناعي..."):
                    model = genai.GenerativeModel('gemini-1.5-flash')
                    
                    prompt = f"""
                    أنت خبير في تحليل البيانات المالية والتجارية للشركات والمحلات.
                    بناءً على ملخص بيانات إكسل التالية:
                    
                    {summary_text}
                    
                    إليك سؤال المستخدم:
                    {user_query}
                    
                    يرجى تقديم تحليل دقيق وإرشادات عملية ومفصلة باللغة العربية بناءً على البيانات.
                    """
                    
                    response = model.generate_content(prompt)
                    
                    st.subheader("💡 نتيجة التحليل والإرشادات:")
                    st.write(response.text)
            else:
                st.warning("يرجى كتابة سؤال أو طلب للذكاء الاصطناعي أولاً.")

    except Exception as e:
        st.error(f"حدث خطأ أثناء قراءة الملف: {e}")
elif not api_key:
    st.info("يرجى إدخال مفتاح Gemini API للمتابعة.")
