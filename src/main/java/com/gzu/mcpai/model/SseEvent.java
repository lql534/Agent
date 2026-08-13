package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class SseEvent {
    private String eventType;
    private String sessionId;
    private String data;
    private long timestamp;

    public enum EventType {
        THINKING, ACTING, PLAN, STEP, SQL, RESULT, ERROR, DONE
    }
}