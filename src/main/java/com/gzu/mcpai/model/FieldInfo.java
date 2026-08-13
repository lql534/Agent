package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FieldInfo {
    private String fieldName;
    private String fieldAlias;
    private String dataType;
    private String description;
    private double relevanceScore;
    private boolean isPrimaryKey;
    private boolean isForeignKey;
    private String refTable;
    private Map<String, Object> metadata;
}