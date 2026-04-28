from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()

def read_file(file_path):
	with open(file_path) as file:
		return file.read()



def speech_to_text(audio_path):
	client = Groq(api_key=os.environ["GROQ_KEY"])

	with open(audio_path, "rb") as file:
	    # Create a transcription of the audio file
	    transcription = client.audio.transcriptions.create(
	      file=file,
	      model="whisper-large-v3-turbo", # Required model to use for transcription
	      prompt="Specify context or spelling",  # Optional
	      response_format="verbose_json",  # Optional
	      timestamp_granularities = ["word", "segment"], # Optional (must set response_format to "json" to use and can specify "word", "segment" (default), or both)
	      language="fr",
	      temperature=0.0
	    )

	    return transcription.text



def sentiment_analysis(message):
	client = Groq(api_key=os.environ["GROQ_KEY"])

	chat_completion = client.chat.completions.create(
		messages=[

			{
				"role": "system",
				"content": read_file(file_path="./context.txt")
			},

			{
				"role": "user",
				"content": message,
			}
		],
		response_format={"type": "json_object"},
		model="llama-3.3-70b-versatile"
	)

	return json.loads(chat_completion.choices[0].message.content)



def get_audio_sentiment_analysis(audio_path):
	transcription = speech_to_text(audio_path)
	sentiment_analysis_dict = sentiment_analysis(message=transcription)
	return sentiment_analysis_dict

if __name__ == "__main__":
	get_audio_sentiment_analysis(audio_path)