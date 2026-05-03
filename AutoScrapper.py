import streamlit as st
import requests
import os
from pathlib import Path

st.title("download pdf for dublin city council monthly meetings")
pdf_links={
    "January 2025": "https://councilmeetings.dublincity.ie/documents/g5391/Public%20minutes%2006th-Jan-2025%2018.15%20Monthly%20Council%20Meeting.pdf?T=11",
    "February 2025": "https://councilmeetings.dublincity.ie/documents/g5404/Public%20minutes%2010th-Feb-2025%2018.15%20Monthly%20Council%20Meeting.pdf?T=11",
    "March 2025": "https://councilmeetings.dublincity.ie/documents/g5435/Public%20minutes%2003rd-Mar-2025%2018.15%20Monthly%20Council%20Meeting.pdf?T=11",
    "April 2025": "https://councilmeetings.dublincity.ie/documents/g5438/Public%20minutes%2007th-Apr-2025%2018.15%20Monthly%20Council%20Meeting.pdf?T=11",
    "May 2025": "https://councilmeetings.dublincity.ie/documents/g5495/Public%20minutes%2012th-May-2025%2018.15%20Monthly%20Council%20Meeting.pdf?T=11",
    }
st.write("Select a month to download the corresponding PDF for the Dublin City Council monthly meeting.")
selected_month = st.selectbox("Select Month", list(pdf_links.keys()))

# download directory Du
download_directory = "./downloads/monthly_meetings/"
os.makedirs(download_directory, exist_ok=True)

#file path for saving the pdf 
file_path=os.path.join(download_directory, f"Dublin_City_Council_Meeting_{selected_month.replace(' ', '_')}.pdf");
if st.button("Download PDF"):
    pdf_url = pdf_links[selected_month]
    response = requests.get(pdf_url)
    if response.status_code == 200:
        with open(file_path, 'wb') as file:
            file.write(response.content)
        st.success(f"PDF for {selected_month} downloaded successfully!")
        file_uri = Path(file_path).resolve().as_uri()
        st.markdown(f"[Click here to open the PDF]({file_uri})")
        
    else:
        st.error("Failed to download the PDF. Please try again later.") 
else:
    st.write("Click the button to download the PDF.")





  