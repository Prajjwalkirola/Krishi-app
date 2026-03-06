package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.ChatHistory;

@Repository
public interface ChatHistoryRepository extends JpaRepository<ChatHistory, Long> {

    List<ChatHistory> findByUserIdAndPageContextOrderByCreatedAtDesc(Long userId, String pageContext);

    void deleteByUserIdAndPageContext(Long userId, String pageContext);

    List<ChatHistory> findByUserIdOrderByCreatedAtDesc(Long userId);
}
