package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class TableInfo {
    private String tableName;
    private String tableAlias;
    private String description;
    private double relevanceScore;
    private List<FieldInfo> fields;
    private Map<String, Object> metadata;
}