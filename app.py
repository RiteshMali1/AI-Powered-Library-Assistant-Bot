import os
import gradio as gr
from chatbot import respond, MODEL
from book_search import CATALOGUE

def send(question, history, context, ai):
    if not question.strip(): return '',history,context
    answer, new_context, _, _=respond(question,context,ai)
    return '', history+[{'role':'user','content':question},{'role':'assistant','content':answer}],new_context

with gr.Blocks(title='Library Assistant Bot') as demo:
    gr.Markdown('# Library Assistant Bot\nFind books by topic, title or author.')
    with gr.Row():
        with gr.Column(scale=4):
            chat=gr.Chatbot(height=530,placeholder='Ask for a book recommendation to get started.',label='Library conversation',elem_id='library-chat')
            with gr.Row():
                question=gr.Textbox(placeholder='Example: Suggest Python books for beginners',show_label=False,scale=5,elem_id='question')
                submit=gr.Button('Send',variant='primary',scale=1,elem_id='send')
        with gr.Column(scale=1,min_width=235):
            gr.Markdown(f'### Library catalogue\n**{len(CATALOGUE)} books** · Sample data\n\n**{sum(CATALOGUE.status=="Available")} available**\n\nAsk about a topic, author, title or availability. Shelf and status values are simulated.')
            ai=gr.Checkbox(value=True,label='Use live AI when configured')
            gr.Markdown('**API:** '+('Key configured' if os.getenv('GROQ_API_KEY') else 'Not configured; offline demo mode'))
            clear=gr.Button('Clear conversation',elem_id='clear')
    context=gr.State('')
    question.submit(send,[question,chat,context,ai],[question,chat,context])
    submit.click(send,[question,chat,context,ai],[question,chat,context])
    clear.click(lambda: ('',[],''),None,[question,chat,context])

if __name__=='__main__':
    demo.launch(server_name='127.0.0.1',server_port=int(os.getenv('APP_PORT','7860')),inbrowser=False,theme=gr.themes.Soft(primary_hue='teal'),footer_links=[])
