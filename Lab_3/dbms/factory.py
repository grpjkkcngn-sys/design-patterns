from .builder import TableBuilder
from .data_types import IntegerType, StringType, BooleanType, DateType

class TableFactory:
    _type_map = {
        "int": IntegerType,
        "string": StringType,
        "bool": BooleanType,
        "date": DateType
    }

    @staticmethod
    def create_table_from_schema(name, schema):
        builder = TableBuilder(name)
        for col in schema.get("columns", []):
            type_str = col.get("type", "string")
            type_class = TableFactory._type_map.get(type_str)
            
            # Обробка StringType з max_length
            if type_str == "string" and "max_length" in col:
                data_type = type_class(max_length=col["max_length"])
            else:
                data_type = type_class()
                
            builder.add_column(
                col["name"],
                data_type,
                nullable=col.get("nullable", True),
                primary_key=col.get("primary_key", False),
                foreign_key=col.get("foreign_key")
            )
        return builder.build()
