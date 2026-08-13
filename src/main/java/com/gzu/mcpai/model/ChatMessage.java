package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ChatMessage {
    private String id;
    private String role;
    private String content;
    private MessageType type;
    private LocalDateTime timestamp;
    private String sessionId;

    public enum MessageType {
        TEXT, THINK, ACT, SQL, RESULT, ERROR
    }
}