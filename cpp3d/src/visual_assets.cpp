#include "raylib.h"

#include <cmath>
#include <filesystem>
#include <iostream>
#include <stdexcept>

namespace {
constexpr int ENV_W = 1536, ENV_H = 864;
constexpr int VIOLET_W = 1024, VIOLET_H = 1536;

void box(Vector3 p, Vector3 s, Color c) { DrawCubeV(p, s, c); }
void limb(Vector3 a, Vector3 b, float r, Color c) {
    DrawCylinderEx(a, b, r, r * 0.88f, 14, c);
    DrawSphereEx(a, r, 12, 12, c);
    DrawSphereEx(b, r * 0.88f, 12, 12, c);
}
void archPillar(float x, float z, float height, Color stone) {
    box({x, height * 0.5f, z}, {0.52f, height, 0.62f}, stone);
    box({x, height + 0.10f, z}, {0.72f, 0.22f, 0.82f}, {104, 104, 119, 255});
}
void drawBanner(float x, float y, float z) {
    box({x, y, z}, {0.035f, 2.5f, 0.035f}, {77, 65, 53, 255});
    box({x + 0.20f, y - 0.70f, z}, {0.52f, 1.15f, 0.045f}, {34, 30, 39, 255});
    DrawSphereEx({x + 0.20f, y - 0.45f, z - 0.035f}, 0.13f, 10, 10, {196, 145, 66, 255});
}
void drawTorch(float x, float y, float z) {
    DrawCylinder({x, y - 0.22f, z}, 0.07f, 0.09f, 0.55f, 10, {65, 51, 42, 255});
    DrawSphereEx({x, y + 0.12f, z}, 0.13f, 10, 10, {255, 166, 72, 255});
    DrawSphereEx({x, y + 0.20f, z}, 0.07f, 10, 10, {255, 220, 135, 255});
}
void drawBasgiath() {
    const Color stone{76, 77, 91, 255}, edge{112, 111, 124, 255};
    const Color shadow{30, 35, 49, 255};
    // Deep gorge and distant mountain silhouettes.
    box({0, -1.0f, 8.0f}, {38, 1.0f, 22}, {35, 43, 58, 255});
    for (int i = 0; i < 9; ++i) {
        const float x = -17.0f + i * 4.2f;
        DrawSphereEx({x, 2.2f + (i % 3) * 0.7f, 8.5f}, 3.2f, 12, 12,
                     (i % 2) ? Color{64, 77, 94, 255} : Color{51, 66, 83, 255});
    }
    // Main fortress mass, towers and connecting elevated bridges.
    box({0, 7.0f, 5.2f}, {22, 14, 2.2f}, shadow);
    for (int i = 0; i < 5; ++i) {
        float x = -9.0f + i * 4.5f;
        box({x, 10.0f, 4.6f}, {2.8f, 11.0f + (i % 2) * 2.0f, 2.0f}, stone);
        box({x, 16.0f + (i % 2) * 2.0f, 4.6f}, {3.5f, 0.65f, 2.5f}, edge);
        DrawCylinder({x, 18.0f + (i % 2) * 2.0f, 4.6f}, 1.25f, 0.0f, 2.2f, 8, shadow);
        box({x, 5.5f, 3.95f}, {1.0f, 5.0f, 0.08f}, {21, 28, 43, 255});
        box({x, 5.5f, 3.84f}, {0.62f, 4.5f, 0.05f}, {164, 112, 62, 255});
    }
    // High bridge and distant arched supports.
    for (int i = 0; i < 4; ++i) {
        float x = -11.0f + i * 7.2f;
        box({x, 5.4f, 1.0f}, {0.55f, 8.0f, 0.7f}, stone);
    }
    box({0, 9.5f, 1.0f}, {29.0f, 0.55f, 1.0f}, edge);
    // Staircase foreground: broad, ascending, individually modelled treads.
    for (int i = 0; i < 28; ++i) {
        float z = 2.8f - i * 0.43f;
        float y = i * 0.19f;
        box({0, y - 0.10f, z}, {10.5f, 0.20f, 0.48f}, stone);
        box({0, y + 0.012f, z + 0.025f}, {10.55f, 0.035f, 0.49f}, edge);
        box({-5.45f, y + 0.03f, z}, {0.42f, 0.34f, 0.55f}, stone);
        box({5.45f, y + 0.03f, z}, {0.42f, 0.34f, 0.55f}, stone);
    }
    // Balustrades and repeating stone uprights.
    for (int side : {-1, 1}) {
        float sx = side * 5.9f;
        box({sx, 2.0f, -2.6f}, {0.38f, 0.48f, 14.0f}, edge);
        for (int i = 0; i < 12; ++i) {
            float z = 3.0f - i * 0.82f;
            float y = i * 0.16f + 0.3f;
            box({sx, y + 0.30f, z}, {0.34f, 0.60f, 0.28f}, stone);
        }
        archPillar(side * 6.0f, 2.6f, 4.0f, edge);
        drawTorch(side * 6.0f, 4.5f, 2.6f);
    }
    // Gothic side wall, banners, buttresses and torchlight.
    box({-8.2f, 5.2f, -2.0f}, {1.0f, 11.0f, 15.0f}, shadow);
    for (int i = 0; i < 4; ++i) {
        float z = 3.0f - i * 3.8f;
        box({-7.55f, 5.3f, z}, {0.45f, 10.8f, 0.7f}, stone);
        drawBanner(-7.15f, 10.0f, z);
        drawTorch(-6.9f, 3.0f, z + 0.6f);
    }
    // Waterfalls as translucent blue-white vertical ribbons in the gorge.
    for (int i = 0; i < 5; ++i) {
        float x = -13.0f + i * 6.5f;
        box({x, 2.0f, 8.0f}, {0.32f, 8.0f, 0.12f}, {139, 179, 197, 180});
        box({x + 0.35f, 1.5f, 8.1f}, {0.12f, 6.0f, 0.08f}, {190, 208, 214, 150});
    }
}
void renderEnvironment(const std::filesystem::path& out) {
    SetConfigFlags(FLAG_WINDOW_HIDDEN);
    InitWindow(64, 64, "Basgiath environment asset");
    if (!IsWindowReady()) throw std::runtime_error("OpenGL context unavailable");
    RenderTexture2D target = LoadRenderTexture(ENV_W, ENV_H);
    Camera3D cam{};
    cam.position = {13.5f, 10.0f, 23.0f};
    cam.target = {0.0f, 5.2f, 0.0f};
    cam.up = {0, 1, 0}; cam.fovy = 47.0f; cam.projection = CAMERA_PERSPECTIVE;
    BeginTextureMode(target);
    ClearBackground({103, 116, 132, 255});
    BeginMode3D(cam);
    drawBasgiath();
    EndMode3D();
    EndTextureMode();
    Image img = LoadImageFromTexture(target.texture);
    ImageFlipVertical(&img);
    if (!ExportImage(img, (out / "basgiath_environment.png").string().c_str()))
        throw std::runtime_error("Could not export environment image");
    UnloadImage(img); UnloadRenderTexture(target); CloseWindow();
}
void drawViolet() {
    const Color skin{224, 185, 164, 255}, tunic{218, 210, 190, 255};
    const Color leather{86, 59, 43, 255}, trousers{74, 61, 55, 255};
    const Color hair{83, 55, 48, 255}, silver{167, 174, 181, 255};
    const Color boot{42, 38, 38, 255};
    // Slim silhouette, boots and trousers.
    for (int side : {-1, 1}) {
        float z = side * 0.17f;
        limb({0.0f, 1.05f, z}, {side * 0.07f, 0.55f, z}, 0.13f, trousers);
        limb({side * 0.07f, 0.55f, z}, {side * 0.13f, 0.12f, z}, 0.105f, trousers);
        box({side * 0.18f, 0.08f, z + 0.05f}, {0.48f, 0.18f, 0.28f}, boot);
        box({side * 0.18f, 0.22f, z}, {0.25f, 0.42f, 0.25f}, boot);
    }
    // Tunic torso, waist, leather belt and cross-body pack straps.
    DrawCubeV({0, 1.82f, 0}, {0.82f, 1.18f, 0.48f}, tunic);
    DrawSphereEx({0, 2.28f, 0}, 0.40f, 18, 18, tunic);
    box({0, 1.28f, 0}, {0.80f, 0.15f, 0.54f}, leather);
    box({0, 1.28f, -0.29f}, {0.16f, 0.16f, 0.04f}, {181, 145, 87, 255});
    // Arms and leather wrist wraps.
    for (int side : {-1, 1}) {
        limb({side * 0.42f, 2.22f, 0}, {side * 0.58f, 1.72f, -0.02f}, 0.13f, tunic);
        limb({side * 0.58f, 1.72f, -0.02f}, {side * 0.50f, 1.34f, 0.02f}, 0.10f, skin);
        box({side * 0.52f, 1.48f, 0.02f}, {0.25f, 0.20f, 0.26f}, leather);
    }
    // Heavy travel rucksack, straps and rolled blanket.
    box({0, 1.98f, 0.43f}, {0.82f, 1.20f, 0.50f}, {76, 61, 43, 255});
    DrawCylinder({0, 2.72f, 0.48f}, 0.18f, 0.18f, 0.94f, 16, {129, 103, 70, 255});
    for (int side : {-1, 1}) {
        limb({side * 0.36f, 2.42f, 0.24f}, {side * 0.25f, 1.35f, 0.25f}, 0.055f, leather);
    }
    // Head, neck and softly sculpted facial planes.
    DrawCylinder({0, 2.47f, 0}, 0.13f, 0.13f, 0.25f, 12, skin);
    DrawSphereEx({0, 2.88f, 0}, 0.31f, 24, 24, skin);
    DrawSphereEx({0, 3.00f, 0.18f}, 0.18f, 16, 16, skin);
    for (int side : {-1, 1}) {
        DrawSphereEx({side * 0.12f, 2.94f, -0.255f}, 0.035f, 10, 10, {124, 151, 155, 255});
        DrawSphereEx({side * 0.12f, 2.94f, -0.285f}, 0.017f, 8, 8, {38, 42, 45, 255});
        DrawSphereEx({side * 0.31f, 2.88f, 0}, 0.07f, 10, 10, skin);
    }
    // Hair cap and a thick braid with silver transition toward its end.
    DrawSphereEx({0, 3.10f, 0.01f}, 0.33f, 18, 18, hair);
    for (int i = 0; i < 16; ++i) {
        float q = static_cast<float>(i) / 15.0f;
        Vector3 p{0.20f + 0.12f * std::sin(q * 3.0f), 2.94f - q * 1.55f, -0.02f};
        DrawSphereEx(p, 0.105f - q * 0.025f, 12, 12, q > 0.62f ? silver : hair);
    }
    // Small braids framing the temples.
    for (int side : {-1, 1}) {
        for (int i = 0; i < 5; ++i) {
            DrawSphereEx({side * (0.25f + i * 0.025f), 3.02f - i * 0.13f, 0.02f},
                         0.065f, 10, 10, hair);
        }
    }
}
void renderViolet(const std::filesystem::path& out) {
    SetConfigFlags(FLAG_WINDOW_HIDDEN);
    InitWindow(64, 64, "Violet character asset");
    if (!IsWindowReady()) throw std::runtime_error("OpenGL context unavailable");
    RenderTexture2D target = LoadRenderTexture(VIOLET_W, VIOLET_H);
    Camera3D cam{};
    cam.position = {5.4f, 2.5f, -8.0f};
    cam.target = {0.0f, 1.75f, 0.0f};
    cam.up = {0, 1, 0}; cam.fovy = 35.0f; cam.projection = CAMERA_PERSPECTIVE;
    BeginTextureMode(target);
    ClearBackground({28, 29, 38, 255});
    BeginMode3D(cam);
    DrawPlane({0, -0.06f, 0}, {20, 20}, {47, 45, 48, 255});
    drawViolet();
    EndMode3D();
    EndTextureMode();
    Image img = LoadImageFromTexture(target.texture);
    ImageFlipVertical(&img);
    if (!ExportImage(img, (out / "violet_character.png").string().c_str()))
        throw std::runtime_error("Could not export Violet image");
    UnloadImage(img); UnloadRenderTexture(target); CloseWindow();
}
}
int main(int argc, char** argv) {
    try {
        const std::filesystem::path out = argc > 1 ? argv[1] : "visuals";
        std::filesystem::create_directories(out);
        renderEnvironment(out);
        renderViolet(out);
        std::cout << "Created static 3D visual assets in " << out << "\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
