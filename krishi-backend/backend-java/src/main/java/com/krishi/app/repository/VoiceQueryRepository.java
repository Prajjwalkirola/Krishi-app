package com.krishi.app.repository;

import com.krishi.app.model.VoiceQuery;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface VoiceQueryRepository extends JpaRepository<VoiceQuery, Long> {
    List<VoiceQuery> findByFarmerIdOrderByCreatedAtDesc(Long farmerId);
    List<VoiceQuery> findByQueryType(String queryType);
    List<VoiceQuery> findByLanguage(String language);
    List<VoiceQuery> findByCallSessionId(Long callSessionId);
}
