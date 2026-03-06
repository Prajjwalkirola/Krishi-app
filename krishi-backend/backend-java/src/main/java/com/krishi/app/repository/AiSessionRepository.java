package com.krishi.app.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.AiSession;

@Repository
public interface AiSessionRepository extends JpaRepository<AiSession, Long> {

    Optional<AiSession> findBySessionId(String sessionId);

    Optional<AiSession> findByUserIdAndPageContextAndActive(Long userId, String pageContext, boolean active);

    void deleteByUserIdAndPageContext(Long userId, String pageContext);
}
