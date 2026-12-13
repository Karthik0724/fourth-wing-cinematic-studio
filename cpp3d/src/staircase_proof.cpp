#include "raylib.h"

#include <cmath>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

namespace {
constexpr int W = 540;
constexpr int H = 960;
constexpr int FPS = 24;
constexpr int SECONDS = 12;
constexpr int FRAMES = FPS * SECONDS;
constexpr float PI = 3.14159265358979323846f;

float clamp01(float x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
float smooth(float a, float b, float x) {
    const float t = clamp01((x - a) / (b - a));
    return t * t * (3.0f - 2.0f * t);
}
Vector3 add(Vector3 a, Vector3 b) { return {a.x+b.x,a.y+b.y,a.z+b.z}; }
Vector3 mul(Vector3 a, float s) { return {a.x*s,a.y*s,a.z*s}; }

void limb(Vector3 a, Vector3 b, float radius, Color color) {
    DrawCylinderEx(a, b, radius, radius * 0.88f, 10, color);
    DrawSphereEx(a, radius, 8, 8, color);
    DrawSphereEx(b, radius * 0.88f, 8, 8, color);
}

void stoneBox(Vector3 p, Vector3 size, Color c) {
    DrawCubeV(p, size, c);
}

float stairY(float x) {
    const float stepWidth = 0.34f;
    const float rise = 0.19f;
    return std::floor((x + 4.0f) / stepWidth) * rise;
}

void drawEnvironment(float cameraTrack) {
    const Color stone{47, 51, 68, 255};
    const Color stoneLight{68, 72, 91, 255};
    const Color shadow{25, 29, 43, 255};
    const Color warm{255, 202, 139, 255};

    // Staircase: each tread is real 3D geometry with a visible riser.
    for (int i = -14; i < 38; ++i) {
        const float x = -4.0f + i * 0.34f;
        const float top = i * 0.19f;
        stoneBox({x + 0.17f, top - 0.10f, 0.0f}, {0.35f, 0.20f, 3.2f}, stone);
        stoneBox({x + 0.17f, top + 0.012f, 0.0f}, {0.35f, 0.025f, 3.24f}, stoneLight);
    }

    // Fortress wall and repeating masonry blocks.
    stoneBox({cameraTrack, 3.2f, 2.05f}, {24.0f, 8.0f, 0.45f}, shadow);
    for (int row = 0; row < 12; ++row) {
        for (int col = -8; col < 25; ++col) {
            const float offset = (row % 2) ? 0.5f : 0.0f;
            stoneBox({col * 0.78f + offset, 0.45f + row * 0.56f, 1.79f},
                     {0.75f, 0.53f, 0.055f}, (row + col) % 3 == 0 ? stoneLight : stone);
        }
    }

    // Tall arched-looking windows: warm inset panes and stone surrounds.
    for (int i = 0; i < 3; ++i) {
        const float wx = cameraTrack + 1.8f + i * 4.2f;
        stoneBox({wx, 4.2f, 1.68f}, {1.15f, 3.7f, 0.10f}, {18, 22, 35, 255});
        stoneBox({wx, 4.2f, 1.60f}, {0.84f, 3.30f, 0.05f}, warm);
        stoneBox({wx - 0.58f, 4.2f, 1.56f}, {0.12f, 3.85f, 0.16f}, stoneLight);
        stoneBox({wx + 0.58f, 4.2f, 1.56f}, {0.12f, 3.85f, 0.16f}, stoneLight);
    }

    // Outer wall and shadowed depth beyond the stair.
    stoneBox({cameraTrack, -0.5f, -2.0f}, {24.0f, 0.2f, 8.0f}, {17, 20, 31, 255});
}

void drawViolet(float x, float baseY, float t) {
    const Color skin{226, 190, 169, 255};
    const Color tunic{219, 211, 190, 255};
    const Color trousers{88, 65, 53, 255};
    const Color boots{47, 39, 38, 255};
    const Color hair{83, 59, 52, 255};
    const Color silver{166, 170, 174, 255};
    const Color pack{91, 75, 48, 255};

    const float phase = t * 2.0f * PI * 1.05f;
    const float stride = std::sin(phase);
    const float liftA = std::max(0.0f, std::sin(phase));
    const float liftB = std::max(0.0f, std::sin(phase + PI));
    const float bob = 0.035f * std::abs(stride);
    const float y = baseY + bob;

    const Vector3 pelvis{x, y + 1.10f, 0};
    const Vector3 chest{x - 0.04f, y + 1.86f, 0};
    const Vector3 head{x - 0.02f, y + 2.42f, 0};

    // Legs: two independently articulated three-dimensional chains.
    for (int side = 0; side < 2; ++side) {
        const float s = side == 0 ? 1.0f : -1.0f;
        const float swing = side == 0 ? stride : -stride;
        const float lift = side == 0 ? liftA : liftB;
        Vector3 hip{pelvis.x, pelvis.y - 0.08f, s * 0.16f};
        Vector3 foot{x + swing * 0.25f, y + 0.10f + lift * 0.25f, s * 0.18f};
        Vector3 knee{(hip.x + foot.x) * 0.5f + 0.08f,
                     y + 0.58f + lift * 0.10f, s * 0.18f};
        limb(hip, knee, 0.105f, trousers);
        limb(knee, foot, 0.082f, trousers);
        stoneBox({foot.x + 0.10f, foot.y - 0.015f, foot.z},
                 {0.32f, 0.13f, 0.22f}, boots);
    }

    // Torso, pelvis and shoulders are volumetric forms, not screen-space cut-outs.
    DrawSphereEx(pelvis, 0.25f, 12, 12, trousers);
    DrawCubeV(chest, {0.48f, 0.78f, 0.36f}, tunic);
    DrawSphereEx(chest, 0.26f, 12, 12, tunic);

    // Arms counter-swing against the legs.
    for (int side = 0; side < 2; ++side) {
        const float s = side == 0 ? 1.0f : -1.0f;
        const float swing = side == 0 ? -stride : stride;
        Vector3 shoulder{x - 0.03f, y + 2.12f, s * 0.27f};
        Vector3 elbow{x + swing * 0.13f, y + 1.67f, s * 0.31f};
        Vector3 hand{x + swing * 0.25f, y + 1.30f, s * 0.32f};
        limb(shoulder, elbow, 0.085f, tunic);
        limb(elbow, hand, 0.067f, skin);
        DrawSphereEx(hand, 0.075f, 8, 8, skin);
    }

    // Rucksack with straps; slight lag gives it weight.
    const float packLag = 0.045f * std::sin(phase - 0.55f);
    DrawCubeV({x - 0.27f + packLag, y + 1.82f, -0.34f},
              {0.43f, 0.76f, 0.34f}, pack);
    DrawCubeV({x - 0.27f + packLag, y + 1.82f, -0.52f},
              {0.27f, 0.46f, 0.035f}, {119, 96, 59, 255});

    // Head, ears, nose and eyes.
    DrawSphereEx(head, 0.29f, 16, 16, skin);
    DrawSphereEx({head.x + 0.26f, head.y - 0.015f, head.z}, 0.055f, 8, 8, skin);
    DrawSphereEx({head.x + 0.27f, head.y + 0.075f, head.z + 0.105f}, 0.035f, 8, 8, {35, 30, 30, 255});
    DrawSphereEx({head.x + 0.27f, head.y + 0.075f, head.z - 0.105f}, 0.035f, 8, 8, {35, 30, 30, 255});
    DrawSphereEx({head.x + 0.285f, head.y - 0.04f, head.z}, 0.045f, 8, 8, skin);

    // Long brown hair and silver ends, including a swaying braid.
    DrawSphereEx({head.x - 0.10f, head.y + 0.16f, head.z}, 0.30f, 12, 12, hair);
    for (int i = 0; i < 10; ++i) {
        const float q = static_cast<float>(i) / 9.0f;
        const float sway = 0.07f * std::sin(phase - q * 1.8f);
        const Vector3 bead{head.x - 0.24f - q * 0.63f + sway,
                           head.y - 0.08f - q * 0.83f,
                           -0.02f + 0.04f * std::sin(q * PI)};
        DrawSphereEx(bead, 0.075f - q * 0.018f, 8, 8, q > 0.72f ? silver : hair);
    }
}

} // namespace

int main(int argc, char** argv) {
    const std::filesystem::path output = argc > 1 ? argv[1] : "frames";
    std::filesystem::create_directories(output);

    SetTraceLogLevel(LOG_WARNING);
    SetConfigFlags(FLAG_WINDOW_HIDDEN);
    InitWindow(64, 64, "Fourth Wing — staircase proof");
    if (!IsWindowReady()) {
        std::cerr << "Could not initialise the graphics context. Check the Windows graphics driver.\n";
        return 2;
    }
    SetTargetFPS(0);

    RenderTexture2D target = LoadRenderTexture(W, H);
    SetTextureFilter(target.texture, TEXTURE_FILTER_BILINEAR);

    for (int frame = 0; frame < FRAMES; ++frame) {
        const float time = static_cast<float>(frame) / FPS;
        const float progress = smooth(0.0f, static_cast<float>(SECONDS), time);
        const float characterX = -2.6f + progress * 4.2f;
        const float groundY = stairY(characterX);

        Camera3D camera{};
        camera.position = {characterX + 4.0f, groundY + 3.7f, -9.5f};
        camera.target = {characterX, groundY + 1.55f, 0.0f};
        camera.up = {0.0f, 1.0f, 0.0f};
        camera.fovy = 37.0f;
        camera.projection = CAMERA_PERSPECTIVE;

        BeginTextureMode(target);
        ClearBackground({16, 20, 32, 255});
        BeginMode3D(camera);
        drawEnvironment(characterX);
        DrawPlane({characterX, -0.7f, 0}, {30, 0.1f}, {20, 24, 37, 255});
        drawViolet(characterX, groundY, time);
        EndMode3D();

        // Restrained atmospheric particles; no titles or subtitles.
        for (int i = 0; i < 22; ++i) {
            const float px = std::fmod(i * 0.73f + time * (0.12f + (i % 3) * 0.035f), 5.0f) - 2.5f;
            const float py = 0.15f + std::fmod(i * 0.37f + time * 0.18f, 4.8f);
            DrawCircle(W / 2 + static_cast<int>(px * 23.0f), H / 2 - static_cast<int>(py * 28.0f),
                       (i % 4 == 0) ? 2 : 1, Fade({226, 211, 181, 255}, 0.28f));
        }
        EndTextureMode();

        Image image = LoadImageFromTexture(target.texture);
        ImageFlipVertical(&image);
        std::ostringstream name;
        name << "frame_" << std::setw(4) << std::setfill('0') << frame << ".png";
        const auto path = output / name.str();
        if (!ExportImage(image, path.string().c_str())) {
            std::cerr << "Failed to write " << path << "\n";
            UnloadImage(image);
            UnloadRenderTexture(target);
            CloseWindow();
            return 3;
        }
        UnloadImage(image);
        if (frame % 24 == 0) {
            std::cout << "Rendered frame " << frame << " / " << FRAMES << "\n";
        }
    }

    UnloadRenderTexture(target);
    CloseWindow();
    std::cout << "Rendered " << FRAMES << " frames to " << output << "\n";
    return 0;
}
