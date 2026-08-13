from typing import Dict, Any, List
from config import settings
from models.schemas import DGPTableSchema, FieldInfo, MCPToolDefinition


class MCPTools:
    def __init__(self):
        self.governed_tables: Dict[str, DGPTableSchema] = {}

    def get_tool_definitions(self) -> List[MCPToolDefinition]:
        return [
            MCPToolDefinition(
                name="dgp_govern_table",
                description="基于DGP协议治理表结构，注册表schema并进行字段校验",
                input_schema={
                    "type": "object",
                    "properties": {
                        "table_name": {"type": "string"},
                        "table_alias": {"type": "string"},
                        "description": {"type": "string"},
                        "fields": {"type": "array"}
                    },
                    "required": ["table_name", "fields"]
                }
            ),
            MCPToolDefinition(
                name="dgp_validate_field",
                description="校验字段是否符合DGP协议规范",
                input_schema={
                    "type": "object",
                    "properties": {
                        "table_name": {"type": "string"},
                        "field_name": {"type": "string"},
                        "field_value": {"type": "string"}
                    },
                    "required": ["table_name", "field_name"]
                }
            ),
            MCPToolDefinition(
                name="dgp_get_schema",
                description="获取指定表的DGP schema",
                input_schema={
                    "type": "object",
                    "properties": {
                        "table_name": {"type": "string"}
                    },
                    "required": ["table_name"]
                }
            ),
            MCPToolDefinition(
                name="dgp_list_tables",
                description="列出所有已治理的表",
                input_schema={"type": "object", "properties": {}}
            ),
            MCPToolDefinition(
                name="query_data",
                description="查询数据（需要已治理的表）",
                input_schema={
                    "type": "object",
                    "properties": {
                        "table_name": {"type": "string"},
                        "fields": {"type": "array"},
                        "filters": {"type": "object"},
                        "limit": {"type": "integer"}
                    },
                    "required": ["table_name"]
                }
            )
        ]

    def govern_table(self, table_name: str, table_alias: str,
                     description: str, fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        field_objects = []
        for f in fields:
            field_objects.append(FieldInfo(
                field_name=f.get("field_name", ""),
                field_alias=f.get("field_alias", ""),
                data_type=f.get("data_type", "string"),
                description=f.get("description", ""),
                is_primary_key=f.get("is_primary_key", False),
                is_foreign_key=f.get("is_foreign_key", False),
                ref_table=f.get("ref_table", "")
            ))

        schema = DGPTableSchema(
            table_name=table_name,
            table_alias=table_alias,
            description=description,
            fields=field_objects,
            governance_rules={
                "protocol_version": settings.DGP_PROTOCOL_VERSION,
                "governed_at": "",
                "field_count": len(field_objects)
            }
        )
        self.governed_tables[table_name] = schema
        return {"success": True, "table_name": table_name, "field_count": len(field_objects)}

    def validate_field(self, table_name: str, field_name: str,
                       field_value: Any = None) -> Dict[str, Any]:
        if table_name not in self.governed_tables:
            return {"valid": False, "error": f"表 {table_name} 未治理"}
        schema = self.governed_tables[table_name]
        field = next((f for f in schema.fields if f.field_name == field_name), None)
        if not field:
            return {"valid": False, "error": f"字段 {field_name} 不在schema中"}
        return {"valid": True, "field_name": field_name, "data_type": field.data_type}

    def get_schema(self, table_name: str) -> Dict[str, Any]:
        if table_name not in self.governed_tables:
            return {"error": f"表 {table_name} 未治理"}
        schema = self.governed_tables[table_name]
        return {
            "table_name": schema.table_name,
            "table_alias": schema.table_alias,
            "description": schema.description,
            "fields": [
                {
                    "field_name": f.field_name,
                    "field_alias": f.field_alias,
                    "data_type": f.data_type,
                    "description": f.description,
                    "is_primary_key": f.is_primary_key,
                    "is_foreign_key": f.is_foreign_key,
                    "ref_table": f.ref_table
                }
                for f in schema.fields
            ],
            "governance_rules": schema.governance_rules
        }

    def list_tables(self) -> List[Dict[str, Any]]:
        return [
            {
                "table_name": name,
                "table_alias": schema.table_alias,
                "description": schema.description,
                "field_count": len(schema.fields)
            }
            for name, schema in self.governed_tables.items()
        ]


mcp_tools = MCPTools()