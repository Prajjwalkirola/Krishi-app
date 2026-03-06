package com.krishi.app.repository;

import com.krishi.app.model.CallAlert;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface CallAlertRepository extends JpaRepository<CallAlert, Long> {
    List<CallAlert> findByFarmerIdOrderByCreatedAtDesc(Long farmerId);
    List<CallAlert> findByStatus(String status);
    List<CallAlert> findByAlertType(String alertType);
    List<CallAlert> findByPriority(String priority);
    List<CallAlert> findByStatusAndRetryCountLessThan(String status, Integer maxRetries);
    List<CallAlert> findByStatusAndScheduledTimeBefore(String status, LocalDateTime time);
}
