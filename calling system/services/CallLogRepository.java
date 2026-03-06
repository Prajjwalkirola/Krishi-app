package com.krishi.app.repository;

import com.krishi.app.model.CallLog;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;
import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface CallLogRepository extends JpaRepository<CallLog, Long> {
    List<CallLog> findByPhoneNumber(String phoneNumber);
    List<CallLog> findByFarmerIdOrderByCallTimeDesc(Long farmerId);
    List<CallLog> findByCallType(String callType);
    List<CallLog> findByCallPurpose(String callPurpose);
    List<CallLog> findByCallTimeBetween(LocalDateTime start, LocalDateTime end);
    
    @Query(value = "SELECT * FROM call_logs ORDER BY call_time DESC LIMIT ?1", nativeQuery = true)
    List<CallLog> findTopNByOrderByCallTimeDesc(int limit);
}
