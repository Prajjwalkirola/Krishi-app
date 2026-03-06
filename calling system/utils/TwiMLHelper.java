package com.krishi.app.util;

public class TwiMLHelper {
    
    /**
     * Generate basic Say TwiML
     */
    public static String generateSay(String message, String voice) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Say voice=\"" + voice + "\">" + escapeXml(message) + "</Say>\n" +
               "</Response>";
    }
    
    /**
     * Generate Gather TwiML for DTMF input
     */
    public static String generateGather(String prompt, String action, int numDigits, String voice) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Gather numDigits=\"" + numDigits + "\" action=\"" + action + "\" method=\"POST\">\n" +
               "        <Say voice=\"" + voice + "\">" + escapeXml(prompt) + "</Say>\n" +
               "    </Gather>\n" +
               "    <Say voice=\"" + voice + "\">We didn't receive any input. Goodbye!</Say>\n" +
               "</Response>";
    }
    
    /**
     * Generate Speech Gather TwiML
     */
    public static String generateSpeechGather(String prompt, String action, String language, String voice) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Gather input=\"speech\" action=\"" + action + "\" method=\"POST\" " +
               "language=\"" + language + "\" speechTimeout=\"3\" timeout=\"5\">\n" +
               "        <Say voice=\"" + voice + "\">" + escapeXml(prompt) + "</Say>\n" +
               "    </Gather>\n" +
               "    <Say voice=\"" + voice + "\">We didn't receive any input. Goodbye!</Say>\n" +
               "</Response>";
    }
    
    /**
     * Generate Dial TwiML for connecting to advisor
     */
    public static String generateDial(String number, String message, String voice) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Say voice=\"" + voice + "\">" + escapeXml(message) + "</Say>\n" +
               "    <Dial>" + number + "</Dial>\n" +
               "</Response>";
    }
    
    /**
     * Generate Play TwiML for audio playback
     */
    public static String generatePlay(String audioUrl) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Play>" + audioUrl + "</Play>\n" +
               "</Response>";
    }
    
    /**
     * Generate Record TwiML for recording voice
     */
    public static String generateRecord(String action, int maxLength) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Record action=\"" + action + "\" maxLength=\"" + maxLength + "\" />\n" +
               "</Response>";
    }
    
    /**
     * Escape XML special characters
     */
    private static String escapeXml(String text) {
        if (text == null) return "";
        return text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace("\"", "&quot;")
                   .replace("'", "&apos;");
    }
    
    /**
     * Get voice based on language
     */
    public static String getVoiceForLanguage(String language) {
        switch (language) {
            case "hi":
                return "Polly.Aditi";
            case "en":
                return "alice";
            default:
                return "alice";
        }
    }
    
    /**
     * Get language code for Twilio
     */
    public static String getLanguageCode(String language) {
        switch (language) {
            case "hi":
                return "hi-IN";
            case "en":
                return "en-IN";
            default:
                return "en-IN";
        }
    }
}
