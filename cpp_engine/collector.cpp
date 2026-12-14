#include <iostream>
#include <fstream>
#include <string>
#include <regex>
#include <thread>
#include <chrono>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#include <cstring>

const char* SOCKET_PATH = "/tmp/log_anomaly.sock";

int connect_to_ml_engine() {
    int sock = socket(AF_UNIX, SOCK_STREAM, 0);
    if (sock < 0) return -1;

    struct sockaddr_un addr;
    memset(&addr, 0, sizeof(addr));
    addr.sun_family = AF_UNIX;
    strncpy(addr.sun_path, SOCKET_PATH, sizeof(addr.sun_path) - 1);

    std::cout << "[C++] Waiting for Python ML Engine...\n";
    while (connect(sock, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
    std::cout << "[C++] Connected to Python ML Engine!\n";
    return sock;
}

std::string parse_log_to_json(const std::string& line, int line_id) {
    std::regex fail_regex("(Failed password|Invalid user|authentication failure|error)", std::regex_constants::icase);
    std::regex ip_regex("(\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3})");
    
    int is_failed = std::regex_search(line, fail_regex) ? 1 : 0;
    int line_length = static_cast<int>(line.length());
    
    std::smatch ip_match;
    std::string source_ip = "0.0.0.0";
    if (std::regex_search(line, ip_match, ip_regex)) {
        source_ip = ip_match.str(1);
    }

    std::string clean_line;
    for (char c : line) {
        if (c == '"') clean_line += "\\\"";
        else clean_line += c;
    }

    return "{\"id\":" + std::to_string(line_id) +
           ",\"is_failed\":" + std::to_string(is_failed) +
           ",\"length\":" + std::to_string(line_length) +
           ",\"ip\":\"" + source_ip + "\"" +
           ",\"raw\":\"" + clean_line + "\"}\n";
}

int main() {
    std::string log_path = "../logs/sample_auth.log";
    std::ofstream init_file(log_path, std::ios::app);
    init_file.close();

    int sock = connect_to_ml_engine();
    if (sock < 0) return 1;

    std::ifstream file(log_path);
    file.seekg(0, std::ios::end);

    std::string line;
    int line_count = 0;

    std::cout << "[C++] Tailing " << log_path << "...\n";
    while (true) {
        if (std::getline(file, line)) {
            if (!line.empty()) {
                line_count++;
                std::string json_payload = parse_log_to_json(line, line_count);
                if (send(sock, json_payload.c_str(), json_payload.size(), 0) < 0) break;
            }
        } else {
            file.clear();
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
    }
    close(sock);
    return 0;
}
