#pragma once
#include <stdint.h>
#include <stddef.h>

class Sha256 {
public:
    Sha256();
    void update(const uint8_t* data, size_t length);
    void update(const char* data);
    void finalize(uint8_t hash[32]);
    static void computeHex(const char* payload, char* outputHex);

private:
    void transform(const uint8_t chunk[64]);

    uint32_t _state[8];
    uint64_t _bitCount;
    uint8_t  _buffer[64];
};