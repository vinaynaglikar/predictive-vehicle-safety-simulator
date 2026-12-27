
import streamlit as st
import time

st.title('Loop test')
if 'running' not in st.session_state:
    st.session_state.running = False

col1, col2 = st.columns(2)
with col1:
    if st.button('Start'):
        st.session_state.running = True
with col2:
    if st.button('Stop'):
        st.session_state.running = False

spd = st.slider('Speed', 0, 100, 50)
p = st.empty()

if st.session_state.running:
    for i in range(100):
        p.write(f'Tick {i} at speed {spd}')
        time.sleep(0.05)
