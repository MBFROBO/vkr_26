import torch
from .connect import Connect_LLM
from .emb import Embedding
from .context import ContextManager
from transformers import AutoTokenizer, AutoModelForCausalLM


class Model(Connect_LLM, Embedding, ContextManager):
    """Класс для работы с моделью LLM для генерации ответов на вопросы по контексту."""

    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")
        self.model_llm = Connect_LLM()
        self.embeddings = Embedding()
        self.context_manager = ContextManager()


    def generate_answer_local(self, question: str, context: str, max_new_tokens=150):
        prompt = f"Контекст:\n{context}\n\nВопрос: {question}\nОтвет:"
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        outputs = self.model_llm.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=True,
            top_p = 0.95,
            top_k = 50,
            temperature=0.7,
            no_repeat_ngram_size=3,
            pad_token_id=self.tokenizer.eos_token_id,
        )
        answer = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        answer = answer.split("Ответ:")[-1].strip()
        return answer
    
    def init_message_generate(self):
        """
        Инициализирует сообщение для генерации ответа.
        """
        return "Здравствуйте, какую задачу я могу решить для Вас?"
    
    def init_leading_questions(self, question: str):
        prompt = {
            "system": """Сформулируй 3 наводящих вопроса к пользователю, чтобы уточнить детали.
                Пример формата:
                1. Какой заголовок должен быть у задачи?
                2. Кто будет исполнителем?
                3. На какое событие нужно повесить вебхук?

                Выведи только вопросы, без лишнего текста.""",
            
            "user": question,
        }

    def generate_answer(self, question: str, context: str, max_new_tokens=500):
        """
        Генерирует ответ на вопрос с использованием контекста.
        """
        return self.generate_answer_local(question, context, max_new_tokens)
