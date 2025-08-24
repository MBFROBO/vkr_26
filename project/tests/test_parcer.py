from project.database import crud, model
from project.parcelib import scrape_documentation
from project.model import Embedding


def test_parse_documentation_page():
    # Сравниеваем две таблицы
    # Проверяем, есть ли в нашей базе запись с таким id
    # Если есть - ничего не делаем
    # Если нет - добавляем
    modula_database = crud().read_module_configuration()
    for row in modula_database:
        row_data = model.Module_trigger_doc.repr_dataframe(row)
        vector_base_data = crud().read_modula_apidocs(module_id=row_data["id"])
        if len(vector_base_data) == 0 and row_data["link"] is not None:
            description = scrape_documentation(url=row_data["link"])
            embedding = Embedding().to_embeddings(description["content"])
            crud().create_modula_apidocs(
                (
                    str(row_data["id"]),
                    row_data["link"],
                    description["content"],
                    embedding,
                )
            )

    return "OK"

    # result = scrape_documentation(url)
    # return result
