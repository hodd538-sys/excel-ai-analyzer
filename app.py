import streamlit as st
import pandas as pd
import google.generativeai as genai
import os
import zipfile
import io

# ضبط عنوان واجهة التطبيق
st.set_page_config(page_title=" Emad  محلل المبيعات والمشتريات بالذكاء الاصطناعي", layout="wide")

st.title("📊 تطبيق تحليل ملفات المبيعات والمشتريات بالذكاء الاصطناعي")

# إدخال مفتاح Gemini API من المتغيرات أو من القائمة الجانبية
api_key = os.environ.get("GEMINI_API_KEY") or st.sidebar.text_input("أدخل مفتاح Gemini API:", type="password")

if api_key:
    genai.configure(api_key=api_key)

st.write("قم برفع ملفات Excel مفردة، أو اختر عدة ملفات معاً، أو قم برفع مجلد مضغوط (.zip) يحتوي على جميع البيانات.")

# رفع ملفات متعددة أو ملف ZIP
uploaded_files = st.file_uploader(
    "رفع ملفات Excel أو مجلد مضغوط ZIP:", 
    type=["xlsx", "xls", "zip"], 
    accept_multiple_files=True
)

if uploaded_files and api_key:
    summary_text = ""
    processed_files_count = 0

    st.subheader("📋 معاينة البيانات المرفوعة:")

    for uploaded_file in uploaded_files:
        # إذا كان الملف المرفوع عبارة عن مجلد مضغوط ZIP
        if uploaded_file.name.endswith(".zip"):
            st.info(f"📦 جاري فك ضغط المجلد: {uploaded_file.name}")
            with zipfile.ZipFile(uploaded_file, 'r') as z:
                for filename in z.namelist():
                    # تجاهل الملفات المخفية وملفات النظام
                    if filename.endswith(('.xlsx', '.xls')) and not filename.startswith('__MACOSX') and not filename.startswith('~$'):
                        with z.open(filename) as f:
                            try:
                                file_bytes = io.BytesIO(f.read())
                                excel_data = pd.read_excel(file_bytes, sheet_name=None)
                                processed_files_count += 1
                                st.write(f"📁 **الملف:** `{filename}` (من داخل الـ ZIP)")
                                
                                for sheet_name, df in excel_data.items():
                                    st.caption(f"ورقة العمل: {sheet_name}")
                                    st.dataframe(df.head(3))
                                    summary_text += f"\n--- File: {filename} | Sheet: {sheet_name} ---\n"
                                    summary_text += f"Columns: {list(df.columns)}\n"
                                    summary_text += f"Summary Data:\n{df.describe(include='all').to_string()}\n"
                            except Exception as e:
                                st.warning(f"تعذر قراءة الملف {filename}: {e}")

        # إذا كانت ملفات Excel مباشرة
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            try:
                excel_data = pd.read_excel(uploaded_file, sheet_name=None)
                processed_files_count += 1
                st.write(f"📁 **الملف:** `{uploaded_file.name}`")
                
                for sheet_name, df in excel_data.items():
                    st.caption(f"ورقة العمل: {sheet_name}")
                    st.dataframe(df.head(3))
                    summary_text += f"\n--- File: {uploaded_file.name} | Sheet: {sheet_name} ---\n"
                    summary_text += f"Columns: {list(df.columns)}\n"
                    summary_text += f"Summary Data:\n{df.describe(include='all').to_string()}\n"
            except Exception as e:
                st.error(f"خطأ في قراءة {uploaded_file.name}: {e}")

    if processed_files_count > 0:
        st.success(f"تم معالجة {processed_files_count} ملف/ملفات بنجاح!")
        st.divider()

        # قسم الذكاء الاصطناعي
        st.header("🤖 تحليل الذكاء الاصطناعي والإرشادات التجاريّة")
        
        user_query = st.text_area(
            "اكتب سؤالك أو الطلب الخاص بالمبيعات والمشتريات:",
            value="قم بتحليل المبيعات والمشتريات، وحدد المنتجات الأكثر ربحية، وقدم إرشادات ونصائح لتقليل التكاليف وزيادة الأرباح.",
            height=120
        )

        if st.button("🚀 بدء التحليل بالذكاء الاصطناعي", type="primary"):
            if user_query:
                with st.spinner("جاري قراءة البيانات وإعداد التحليل والإرشادات..."):
                    try:
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        
                        prompt = f"""
                        أنت خبير مالي وتجاري متدرب على تحليل بيانات المحلات والمؤسسات التجارية.
                        بناءً على بيانات المبيعات والمشتريات الملخصة من الملفات التالية:

                        {summary_text}

                        سؤال واستفسار المستخدم:
                        {user_query}

                        المطلوب:
                        1. تقديم تحليل شامل ومفصل بالأرقام والاتجاهات بناءً على البيانات.
                        2. تحديد نقاط القوة والضعف (مثل المنتجات الأكثر/الأقل مبيعات أو هامش الربح).
                        3. تقديم إرشادات ونصائح عملية وقابلة للتطبيق لتحسين الأرباح وإدارة المشتريات بشكل أفضل.
                        يرجى تنظيم الإجابة بنقاط واضحة وباللغة العربية.
                        """

                        response = model.generate_content(prompt)

                        st.subheader("📊 تقرير التحليل والإرشادات:")
                        st.markdown(response.text)

                    except Exception as e:
                        st.error(f"حدث خطأ أثناء التواصل مع الذكاء الاصطناعي: {e}")
            else:
                st.warning("يرجى إدخال السؤال أو طلب التحليل أولاً.")

elif not api_key:
    st.info("💡 يرجى إدخال مفتاح Gemini API في الشريط الجانبي أو ضبطه في Environment Variables للبدء.")
