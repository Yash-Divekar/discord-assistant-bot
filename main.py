import os
import discord
from discord.ext import commands, tasks
import random

intents = discord.Intents.default()
intents.message_content = True  # Enable message content intent

bot = commands.Bot(command_prefix='!', intents=intents)

# List of questions and their correct answers
questions = [
    {"question": "What has keys but can't open locks?", "answer": "piano"},
    {"question": "I speak without a mouth and hear without ears. I have no body, but I come alive with the wind. What am I?", "answer": "echo"},
    {"question": "The more of this there is, the less you see. What is it?", "answer": "darkness"},
    {"question": "What can travel around the world while staying in the corner?", "answer": "stamp"},
    {"question": "What has a head, a tail, but no body?", "answer": "coin"},
    # Add more riddles here (total 20)
]

# Tracking player attempts and scores
user_attempts = {}
user_scores = {}

current_question_index = 0  # Start from the first question
max_attempts = 3  # Limit the number of attempts per user

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}!')
    await bot.get_channel(1337086261185351753).send("The riddle game has started! Let's begin with the first question.")

    # Start asking questions
    ask_question.start()

@tasks.loop(seconds=5)
async def ask_question():
    global current_question_index
    if current_question_index < len(questions):
        # Get the current question
        question = questions[current_question_index]["question"]
        answer = questions[current_question_index]["answer"]

        # Ask the question in the server (use a channel ID here)
        channel = bot.get_channel(1337086261185351753)
        await channel.send(f"Question {current_question_index + 1}: {question}")
        
        # Reset the user attempts for this round
        user_attempts.clear()

    else:
        # If all questions have been asked
        await bot.get_channel(1337086261185351753).send("All questions have been asked! Thank you for playing!")
        ask_question.stop()

@bot.event
async def on_message(message):
    global current_question_index

    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    # Check if we're in the middle of asking a question
    if current_question_index < len(questions):
        correct_answer = questions[current_question_index]["answer"]

        # Limit the number of attempts per user
        if message.author.id not in user_attempts:
            user_attempts[message.author.id] = 0

        # Track user attempts
        if user_attempts[message.author.id] < max_attempts:
            # Increase the attempt counter for the user
            user_attempts[message.author.id] += 1

            # Check if the answer is correct
            if message.content.lower() == correct_answer.lower():
                user_scores[message.author.id] = user_scores.get(message.author.id, 0) + 1
                await message.channel.send(f"Correct! {message.author.mention} got it right! The answer was: {correct_answer}")

                # Move to the next question
                current_question_index += 1
                await bot.get_channel(1337086261185351753).send(f"Next Question {current_question_index + 1} coming up!")
                
                # Reset the user attempts for the next round
                user_attempts.clear()

            else:
                attempts_left = max_attempts - user_attempts[message.author.id]
                await message.channel.send(f"Incorrect, {message.author.mention}. You have {attempts_left} attempts left!")

        else:
            await message.channel.send(f"{message.author.mention}, you've used all your attempts for this question.")
        
    await bot.process_commands(message)

# Start the bot with your token
bot.run(os.getenv('DISCORD_TOKEN', 'YOUR_DISCORD_TOKEN_HERE'))
