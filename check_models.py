import google.generativeai as genai
genai.configure(api_key="AIzaSyCDEVnGqP--zggsKPeQ-_DTzjttX4xK20I")

for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)