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
public class SqlResult {
    private String sql;
    private String explanation;
    private List<Map<String, Object>> data;
    private List<String> columns;
    private long rowCount;
    private long executionTimeMs;
    private boolean success;
    private String error;
}