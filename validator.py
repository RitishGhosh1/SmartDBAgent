import sqlparse
def is_safe_sql(sql_query:str)->bool:
    parsed=sqlparse.parse(sql_query)
    if not parsed:
        return False
    statement_type=parsed[0].get_type()
    if statement_type != "SELECT":
        return False
    forbidden_keywords=["INSERT","UPDATE","DELETE","DROP","ALTER","CREATE","TRUNCATE","EXECUTE","MERGE","CALL"]
    for keyword in forbidden_keywords:
        if keyword in sql_query.upper():
            return False
    return True
